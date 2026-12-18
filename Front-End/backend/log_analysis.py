"""Evidence-first diagnostics. Uploaded text is never executed or sent to a model."""
import hashlib
import re
from collections import Counter

from pydantic import BaseModel, Field

from .intelligence import clean, similar
from .db import add, inc, logs, one, rows, services
from .services import open_case, record


class LogInput(BaseModel):
    text: str = Field(min_length=1, max_length=20000)
    service: int
    save: bool = False


# Evidence, potential explanation, next diagnostic step, verification.
rules = [
    ("Database connection pool exhaustion", r"pool.{0,36}(?:exhaust|full|timeout|limit)|too many connections|connection acquisition timed out|remaining connection slots",
     "Long transactions or leaked connections may be occupying the pool.",
     "Inspect pool waiters and the age of open transactions before changing capacity.",
     "Check that waiters drain and new requests can acquire a connection."),
    ("Memory pressure", r"outofmemory|oomkill|out of memory|heap limit|allocation failed|memory exhausted",
     "The process may have exhausted its memory limit. A single failure cannot establish a leak.",
     "Compare live heap size after garbage collection with the container limit.",
     "Look for a stable heap and no further restarts under the same workload."),
    ("CPU saturation", r"cpu.{0,20}(?:throttl|saturat|overload)",
     "Worker demand may exceed the CPU quota.", "Compare hot processes with queue depth and throttling.",
     "Check CPU headroom and queue drain under load."),
    ("Deployment failure", r"crashloopbackoff|imagepullbackoff|(?:deploy|build|rollout|release).{0,25}(?:fail|abort|rollback)",
     "A release or its configuration may be unhealthy.", "Compare the failing revision with the last healthy one.",
     "Check readiness and error rates on the affected revision."),
    ("Service outage", r"\b50[023]\b|econnrefused|connection refused|unreachable|no healthy upstream",
     "An upstream instance or route may be unavailable.", "Check target readiness, routing and upstream health.",
     "Confirm that independent health requests return successful responses."),
    ("API latency spike", r"\b504\b|timed? ?out|deadline exceeded|etimedout|slow query",
     "A dependency may be consuming the request timeout budget.", "Compare per-hop traces with the timeout setting.",
     "Check p95 latency and timeouts against the pre-incident baseline."),
    ("Disk capacity exhausted", r"enospc|no space left|disk quota exceeded",
     "Storage capacity or the inode quota may be exhausted.", "Inspect free bytes and inode usage on the named volume.",
     "Verify writes succeed and free space remains stable."),
    ("DNS resolution failure", r"enotfound|eai_again|nxdomain|getaddrinfo failed|name resolution",
     "A resolver or service record may be unavailable.", "Check the hostname and resolver from the affected network.",
     "Verify repeat lookups and an application request succeed."),
    ("Rate limiting", r"\b429\b|too many requests|rate limit exceeded",
     "Traffic or retries may exceed a quota.", "Compare request volume with quotas and Retry-After headers.",
     "Confirm successful requests resume without a retry spike."),
]


def inspect(c, p):
    service = one(c, services, p.service)
    text = clean(re.sub(r"(?i)\bBearer\s+\S+|[\w.+-]+@[\w.-]+\.\w+", "[redacted]", p.text))
    lines = text.splitlines()
    hits = Counter()
    evidence = []
    signals = []
    for number, line in enumerate(lines, 1):
        found = {j for j, rule in enumerate(rules) if re.search(rule[1], line, re.I)}
        pool = re.search(r"(?i)(?:active connections|pool(?: usage)?)\D{0,8}(\d{1,8})\s*/\s*(\d{1,8})", line)
        if pool and int(pool[2]) > 0 and int(pool[1]) >= int(pool[2]):
            found.add(0)
            signals.append("All reported connection slots are occupied")
        for j, key in [(1, "memory"), (2, "cpu")]:
            value = re.search(rf"(?i)\b{key}\b[^\d]{{0,24}}(\d{{1,3}}(?:\.\d+)?)\s*%", line)
            if value and 90 <= float(value[1]) <= 100:
                found.add(j)
                signals.append(f"{key.upper()} reached {value[1]}% (90% review threshold)")
        if 0 in found:
            found.discard(5)
        if found or re.search(r"(?i)\b(?:error|fatal|panic|exception)\b", line):
            evidence.append(dict(line=number, text=line[:300]))
        hits.update(sorted(found))
    ranked = hits.most_common()
    title, _, cause, check, verify = rules[ranked[0][0]] if ranked else (
        "Unclassified log event", "", "No supported signature is clear.",
        "Collect surrounding errors, a trace ID and recent changes.", "Compare the next request with a healthy trace.")
    digest = hashlib.sha256(text.encode()).hexdigest()[:24]
    signature = "logs-" + digest
    active = rows(c, inc, (inc.c.signature == signature) & (inc.c.service == p.service)
                  & inc.c.resolved.is_(None), 1)
    case = active[0]["id"] if active else None
    if p.save and not case:
        case = open_case(c, title, cause + "\n" + check, p.service, "P2" if ranked else "P3",
                         signature=signature)
        add(c, logs, incident=case, body=text)
        record(c, case, "Log analysis · " + title + " · " + check, True)
    return dict(service=service["name"], title=title, cause=cause, check=check, verify=verify,
                lines=len(lines), evidence=evidence[:12], signals=list(dict.fromkeys(signals))[:10],
                matches=[dict(name=rules[j][0], count=n) for j,n in ranked],
                case=case, history=similar(c, title+"\n"+text, p.service, case or 0, signature) if ranked else [])
