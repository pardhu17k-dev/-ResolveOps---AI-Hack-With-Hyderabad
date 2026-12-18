"""Run the production API in-process against an isolated, temporary database."""
import os, sys, secrets
from pathlib import Path
from tempfile import TemporaryDirectory

scenario = int(sys.argv[1])
approved = sys.argv[2]=="yes"
assert 0<=scenario<6
folder=TemporaryDirectory()
os.environ.update(DATABASE_URL="sqlite:///"+str(Path(folder.name)/"replay.db"),
                  ADMIN_PASSWORD=secrets.token_urlsafe(24),AI_PROVIDER="Rules",DEMO="1")
from backend.main import app, meta, engine
from fastapi.testclient import TestClient

meta.create_all(engine)
with TestClient(app,headers={"X-Resolve":"1"}) as client:
    def request(path,**body):
        url="/api/v1/"+path
        response=client.post(url,json=body) if body else client.get(url)
        response.raise_for_status()
        return response.json()
    request("login",email="engineer@resolve.local",password=os.environ["ADMIN_PASSWORD"])
    before=request("state")
    incident=request(f"simulate/{scenario}",trigger=True)
    assert request(f"simulate/{scenario}",trigger=True)==incident
    d=request(f"incidents/{incident}")
    state=request("state")
    service=next(s for s in state["services"] if s["id"]==d["case"]["service"])
    key=["latency","latency","memory","cpu","errors","errors"][scenario]
    measurements=service["samples"][:4][::-1]
    def count(data):
        return sum(i["status"]=="Resolved" for i in data["incidents"])
    print(f"INC-{incident}   /   {service['name']}   /   {d['case']['severity']}   /   {d['case']['status']}")
    print("Signal      ",key," → ".join(f"{m[key]:g}" for m in measurements))
    print("Threshold   ",state["settings"][key])
    print("Radar       ",next((a["evidence"] for a in state["alerts"] if a["service"]==service["id"]),"No early warning"))
    print("Dedup       Two alerts produced one open incident")
    print("Source     ",d["analysis"]["source"])
    print("Hypothesis ",d["analysis"]["result"]["causes"][0])
    hit=d["similar"][0]
    print(f"Memory      INC-{hit['id']}  /  {hit['score']}% similarity  /  {hit['title']}")
    print("Prior fix  ", hit["report"]["fix"])
    step=d["steps"][0]
    for label in ["action","risk","prerequisites","verification","rollback"]:
        print(f"{label.title():13}",step["data"][label])
    if approved:
        request("recommendations/"+str(step["id"]),rating="Approve sandbox")
        final=request("state")
        checks=next(s for s in final["services"] if s["id"]==service["id"])["samples"][:2]
        assert all(m["status"]=="Operational" for m in checks)
        report=request(f"incidents/{incident}")["reports"][0]
        assert count(final)==count(before)+1
        assert any(h["id"]==incident for h in request("knowledge?q=Sandbox")["history"])
        print("\nApproved sandbox run")
        print(f"Verification   {checks[0][key]:g} and {checks[1][key]:g} · both checks operational")
        print("Resolved       ",count(before),"→",count(final))
        print("Postmortem     ",report["cause"],"/",report["fix"])
        print("Memory         New resolution found in the Knowledge Base")
    else:
        print("\nStopped before approval. No remediation executed.")
engine.dispose()
folder.cleanup()
