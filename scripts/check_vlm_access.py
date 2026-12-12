"""CPU-only checkpoint authorization checks; downloads configs, never weights."""
import modal
app=modal.App('radarena-vlm-access-check')
image=modal.Image.debian_slim(python_version='3.12').pip_install('huggingface_hub==1.33.0')
@app.function(image=image,secrets=[modal.Secret.from_name('huggingface-secret')],timeout=90,retries=0)
def check(models):
    from huggingface_hub import hf_hub_download
    from pathlib import Path
    import hashlib
    result={}
    for name,c in models.items():
        if not c.get('revision'):continue
        try:
            p=Path(hf_hub_download(c['id'],'config.json',revision=c['revision']))
            result[name]={'status':'ok','id':c['id'],'revision':c['revision'],'config_sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
        except Exception as e:
            result[name]={'status':'failed','id':c['id'],'exception_type':type(e).__name__,'http_status':getattr(getattr(e,'response',None),'status_code',None)}
    return result
@app.local_entrypoint()
def main(config:str,output:str='reports/vlm_access_2026-12-05.json'):
    import json
    from pathlib import Path
    result=check.remote(json.loads(Path(config).read_text())['models'])
    Path(output).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
