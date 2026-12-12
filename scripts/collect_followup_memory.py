"""Collect one frozen shared evidence set, with bounded subprocess and cleanup."""
import argparse
import json
from pathlib import Path
import subprocess

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--config',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 c=json.loads(Path(a.config).read_text());app=c['models']['maira']['app'];root=Path(a.output);root.mkdir(parents=True,exist_ok=True)
 status={'status':'running','scope':'image collection only; no text assessments'}
 (root/'collection_status.json').write_text(json.dumps(status,indent=2)+'\n')
 try:
  with (root/'collect.log').open('a') as log:
   result=subprocess.run(['uv','run','--with','modal==1.7.0','python','scripts/run_vlm_matrix.py','--config',a.config,'--model','maira','--output',a.output,'--phase','collect','--execute'],stdout=log,stderr=subprocess.STDOUT,timeout=915)
  status.update(status='completed' if result.returncode==0 else 'failed',exit_code=result.returncode)
 except subprocess.TimeoutExpired:
  status.update(status='timeout')
 finally:
  try:
   cleanup=subprocess.run(['uv','run','--with','modal==1.7.0','modal','app','stop',app,'--yes'],capture_output=True,text=True,timeout=45)
   status.update(cleanup_confirmed=cleanup.returncode==0,cleanup_output=cleanup.stdout+cleanup.stderr)
  except subprocess.TimeoutExpired:status['cleanup_confirmed']=False
  (root/'collection_status.json').write_text(json.dumps(status,indent=2)+'\n')
 if status['status']!='completed' or not status['cleanup_confirmed']:raise SystemExit(1)
