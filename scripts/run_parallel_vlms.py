"""Bounded parallel collection, GPU cleanup, then assessment."""
import argparse,json,subprocess,time,os,signal
from pathlib import Path

def main():
 p=argparse.ArgumentParser();p.add_argument('--config',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 cfg=json.loads(Path(a.config).read_text());root=Path(a.output);root.mkdir(parents=True,exist_ok=True)
 access=json.loads(Path('reports/vlm_access_2026-12-05.json').read_text());active={};states={}
 def save(): (root/'parallel_status.json').write_text(json.dumps(states,indent=2)+'\n')
 def launch(name,phase):
  log=(root/f'{name}.{phase}.log').open('a')
  cmd=['uv','run','--with','modal==1.7.0','python','scripts/run_vlm_matrix.py','--config',a.config,'--model',name,'--output',a.output,'--phase',phase,'--execute']
  proc=subprocess.Popen(cmd,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
  active[name]=(proc,log,time.monotonic(),phase);states[name]={'phase':phase,'status':'running','pid':proc.pid};save()
 def stop(name):
  app=cfg['models'][name].get('app')
  if app:
   with (root/f'{name}.cleanup.log').open('a') as log:
    for retry in range(2):
     try:
      result=subprocess.run(['uv','run','--with','modal==1.7.0','modal','app','stop',app,'--yes'],stdout=log,stderr=subprocess.STDOUT,timeout=25)
      if result.returncode==0:return 'confirmed'
     except subprocess.TimeoutExpired:
      log.write('Cleanup command timeout; retrying\n');log.flush()
    return 'unconfirmed'
  return 'not_applicable'
 try:
  for name,m in cfg['models'].items():
   if m['native_mode']!='openrouter' and access.get(name,{}).get('status')!='ok':states[name]={'status':'access_blocked'};continue
   evidence=root/name/'evidence.jsonl'
   ready=evidence.exists() and len(evidence.read_text().splitlines())==len(cfg['study_ids'])*cfg['repeats']
   launch(name,'assess' if ready else 'collect')
  save()
  while active:
   for name,(proc,log,start,phase) in list(active.items()):
    code=proc.poll();expired=time.monotonic()-start>cfg['models'][name]['max_job_seconds']+15
    if code is None and not expired:continue
    if code is None:os.killpg(proc.pid,signal.SIGTERM);proc.wait(timeout=15);code=124
    log.close();del active[name]
    cleanup=stop(name) if phase=='collect' else states[name].get('cleanup_status','not_applicable')
    if code==0 and phase=='collect':launch(name,'assess')
    else:states[name]={'phase':phase,'status':'completed' if code==0 else 'failed','exit_code':code,'cleanup_status':cleanup};save()
    if name in states:states[name]['cleanup_status']=cleanup;save()
   time.sleep(1)
 finally:
  for name,(proc,log,_,_) in list(active.items()):
   if proc.poll() is None:os.killpg(proc.pid,signal.SIGTERM)
   log.close();states.setdefault(name,{})['cleanup_status']=stop(name)
  save()
if __name__=='__main__':main()
