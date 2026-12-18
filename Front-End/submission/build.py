from pathlib import Path
import json,contextlib,io,nbformat,zipfile,sys,os,subprocess
from nbformat import v4
root=Path(__file__).resolve().parents[1]
os.chdir(root)
drive=root/"Drive"
drive.mkdir(exist_ok=True)
nb=v4.new_notebook(metadata={"kernelspec":{"display_name":"Python 3","language":"python","name":"python3"},"colab":{"name":"ResolveOps AI.ipynb"}})
scope={}
def md(text):nb.cells.append(v4.new_markdown_cell(text))
def code(source,hide=False):
    cell=v4.new_code_cell(source,execution_count=1+sum(c.cell_type=="code" for c in nb.cells))
    if hide:cell.metadata={"collapsed":True,"jupyter":{"source_hidden":True},"cellView":"form"}
    with contextlib.redirect_stdout(io.StringIO()) as stream:exec(source,scope)
    if stream.getvalue():cell.outputs.append(v4.new_output("stream",name="stdout",text=stream.getvalue()))
    nb.cells.append(cell)

md("""# ResolveOps AI  /  Incident lab
**Can you tell why a request takes 1,120 ms?** Try changing one measurement, then replay a failure against the application backend.

Saved outputs are included. For a fresh run, open this file with Google Colaboratory, use the standard CPU runtime and choose **Runtime → Run all**. No API key, Drive mount or companion ZIP is required. The optional backend section may download Python packages. Each run starts with temporary simulated data.

## 1 · Diagnose without an incident title
This notebook experiment uses 21 synthetic observations across seven classes. It ranks each class by the average distance to its two nearest examples after scaling the inputs. **Smaller distances mean closer matches.** A gap below 0.10 or a nearest distance above 0.53 triggers a request for more evidence. These are demonstration thresholds, not calibrated probabilities.""")
code("#@title Inspect the example data and classifier\n"+Path("submission/challenge.py").read_text(encoding="utf8"),True)
code("""#@title Edit the measurements and run this cell
latency_ms = 1120 #@param {type:"number"}
cpu = 32 #@param {type:"number"}
memory = 48 #@param {type:"number"}
errors = 4 #@param {type:"number"}
pool_use = 98 #@param {type:"number"}
recent_rollout = False #@param {type:"boolean"}
observation = [latency_ms, cpu, memory, errors, pool_use, int(recent_rollout)]
assessment = explain(observation)""")
md("""### A controlled comparison
Hold latency, CPU, memory, errors and deployment state constant. Change only the proportion of connections in use. This comparison identifies what moves the model's decision. It cannot establish causation.""")
code("""for pool in (98,64,32):
    print(f"\\nPool use {pool}%")
    explain([1120,32,48,4,pool,0])""")
md("""## 2 · Run the ResolveOps backend
This section exercises FastAPI, SQLAlchemy, monitoring, the incident timeline, historical retrieval, sandbox recovery and the Knowledge Base. The app uses its deterministic diagnostics here. The experiment above runs separately.

The setup cell contains readable copies of the backend modules. It creates an isolated temporary folder and starts a Python subprocess. The subprocess uses an in-process test client. It never exposes a server or connects to monitored infrastructure.""")
files={p.as_posix():p.read_text(encoding="utf8") for p in sorted(Path('backend').glob('*.py'))}
files["replay.py"]=Path("submission/replay.py").read_text(encoding="utf8")
deps=[s for s in Path("requirements.txt").read_text().splitlines() if s.split('==')[0] in ('fastapi','sqlalchemy','pgvector','pyjwt','argon2-cffi','httpx')]
code('''#@title Prepare an isolated backend and its Python dependencies
from pathlib import Path
import sys,os,tempfile,subprocess
sandbox = tempfile.TemporaryDirectory()
work = Path(sandbox.name)
files = '''+json.dumps(files,ensure_ascii=False,indent=2)+'''
for name,source in files.items():
    target=work/name
    target.parent.mkdir(exist_ok=True)
    target.write_text(source,encoding="utf8")
deps = '''+repr(deps)+'''
env = dict(os.environ, PYTHONUTF8="1", PYTHONPATH=str(work/"packages"))
def run(*args,check=True):
    result=subprocess.run([sys.executable,*args],cwd=work,env=env,encoding="utf8",capture_output=True)
    if check and result.returncode:
        raise RuntimeError(result.stderr[-1600:])
    return result
if run("-c","import backend.main,fastapi.testclient",check=False).returncode:
    run("-m","pip","install","--quiet","--target",str(work/"packages"),*deps)
def replay(scenario,approved=False):
    print(run("replay.py",str(scenario),"yes" if approved else "no").stdout)
print("Sandbox ready. No production credentials or external model required.")''',True)
code('''#@title Choose a failure and inspect the proposed action
scenarios = ["Database connection pool exhaustion","API latency spike","Memory leak","CPU utilization spike","Service outage","Deployment failure"]
failure = "Database connection pool exhaustion" #@param ["Database connection pool exhaustion","API latency spike","Memory leak","CPU utilization spike","Service outage","Deployment failure"]
selected = scenarios.index(failure)
replay(selected)''')
md("""### 3 · Verify recovery
Review the action above. To authorize a fresh replay with the same scenario and simulated fix, tick the box and run this cell. The check starts from the same seed, repeats the alert, applies sandbox recovery, then queries the Knowledge Base. Closing the runtime discards the sandbox.""")
code('''#@title Approve a simulated recovery
approve_sandbox = False #@param {type:"boolean"}
if approve_sandbox:
    replay(selected,True)
else:
    print("Waiting for approval. Saved results from a separate approved run appear below.")''')
results=[]
for n in range(6):
    out=scope["run"]("replay.py",str(n),"yes").stdout
    assert "New resolution found" in out
    results.append(out)
    print(out if n==0 else out.splitlines()[0],flush=True)
Path("submission/results.json").write_text(json.dumps(results,ensure_ascii=False),encoding="utf8")
md("### Saved verification · six separate approved test runs\nThese results were recorded during packaging. Editing the scenario above changes only the live replay.\n\n"+'\n'.join("#### "+name+"\n\n```text\n"+out+"```\n" for name,out in zip(scope["scenarios"],results)))
nbformat.validate(nb)
nbformat.write(nb,drive/"02 ResolveOps AI.ipynb")
print("Validated notebook",flush=True)
