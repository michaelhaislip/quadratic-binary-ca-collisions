"""Bounded offline verification; all changes go to disposable scratch space."""
from pathlib import Path
import hashlib,json,os,shutil,subprocess,sys,tempfile,time
ROOT=Path(__file__).resolve().parent
def main():
 if sys.flags.optimize: raise RuntimeError('Assertions required; do not use -O')
 if sys.version_info<(3,10): raise RuntimeError('Python>=3.10 required')
 manifest=json.loads((ROOT/'MANIFEST.json').read_text(encoding='utf-8'))
 for name,facts in manifest['files'].items():
  if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=facts['sha256']: raise RuntimeError('Hash mismatch: '+name)
 provenance=json.loads((ROOT/'metadata/provenance.json').read_text(encoding='utf-8'))
 receipts=[]; start=time.monotonic()
 # Avoid restrictive temporary-dir ACLs on Windows: use mkdir with default mode.
 parent=Path(tempfile.gettempdir()).resolve()
 import uuid
 work=parent/('research-replay-'+uuid.uuid4().hex);work.mkdir()
 try:
  target=work/'release';shutil.copytree(ROOT,target,ignore=shutil.ignore_patterns('__pycache__'))
  for name in provenance['verification_programs']:
   cmd=[sys.executable,'-B','-X','utf8',str(target/name)]
   env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1');env.pop('PYTHONPATH',None)
   p=subprocess.run(cmd,cwd=work,env=env,capture_output=True,text=True,encoding='utf-8',timeout=300)
   receipts.append(dict(program=name,exit_code=p.returncode,stdout=p.stdout,stderr=p.stderr))
   if p.returncode: print(json.dumps(dict(status='FAIL',results=receipts),indent=2));return p.returncode
 finally:
  resolved=work.resolve()
  if resolved.parent!=parent or not resolved.name.startswith('research-replay-'):raise RuntimeError('Cleanup containment')
  shutil.rmtree(resolved)
 print(json.dumps(dict(status='PASS',python=sys.version,platform=sys.platform,seconds=time.monotonic()-start,results=receipts),indent=2))
 return 0
if __name__=='__main__':sys.exit(main())
