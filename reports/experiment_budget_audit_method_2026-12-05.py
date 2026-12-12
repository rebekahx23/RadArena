"""Offline accounting snapshot. Run from project root; no provider calls."""
import collections, hashlib, json
from pathlib import Path
from datetime import datetime, timezone
ROOT=Path('runs'); NOW=datetime.now(timezone.utc); stem=Path('reports/experiment_budget_audit_2026-12-05')
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def stamp(s):return datetime.fromisoformat(s.replace('Z','+00:00'))
inputs=[]; errors=[]; calls={}; raw=0
for p in sorted(ROOT.rglob('calls.jsonl')):
 if any(s.startswith('implementation') for s in p.parts):continue
 data=p.read_bytes(); inputs.append({'path':str(p),'sha256':hashlib.sha256(data).hexdigest()}); starts={}
 for line in data.decode().splitlines():
  try:r=json.loads(line)
  except Exception:errors.append(str(p));continue
  n=r.get('call_number')
  if r.get('event')=='start':
   starts[n]=digest(r); calls.setdefault(starts[n],{'start':r,'ends':[],'paths':set()})['paths'].add(str(p))
  elif r.get('event')=='end':
   raw+=r.get('accounted_cost_usd',0)
   key=starts.get(n)
   if key:calls[key]['ends'].append(r)
   else:errors.append(f'{p}: orphan end {n}')
bydate=collections.defaultdict(float); accounted=0; unknown=0; incomplete=0
for v in calls.values():
 if v['ends']:
  charge=max(r.get('accounted_cost_usd',v['start'].get('reserved_cost_usd',0)) for r in v['ends'])
  unknown+=int(any(not r.get('cost_known') for r in v['ends']))
 else:charge=v['start'].get('reserved_cost_usd',0);incomplete+=1
 accounted+=charge;bydate[v['start'].get('timestamp_utc','undated')[:10]]+=charge
attempts={}; dev={}; windows=collections.defaultdict(list)
state_path=Path('reports/experiment_budget_modal_state_2026-12-05.json')
state_data=state_path.read_bytes(); inputs.append({'path':str(state_path),'sha256':hashlib.sha256(state_data).hexdigest()})
app_names={'lingshu':'radarena-lingshu7b','maira':'radarena-maira2','chexagent':'radarena-chexagent2','medgemma_e4b':'radarena-medgemma2','medgemma26':'radarena-medgemma26'}
app_states=json.loads(state_data)
for app in app_states:
 app['created_dt']=stamp(app['created_at']);app['stopped_dt']=stamp(app['stopped_at']) if app.get('stopped_at') else NOW
for p in sorted(ROOT.rglob('attempts.jsonl')):
 data=p.read_bytes();inputs.append({'path':str(p),'sha256':hashlib.sha256(data).hexdigest()})
 for line in data.decode().splitlines():
  r=json.loads(line)
  if r.get('kind')!='collect' or p.parent.name=='qwen':continue
  key=r['attempt_id'];v=attempts.setdefault(key,{'model':p.parent.name,'events':{},'paths':set()});v['events'][r['event']]=r;v['paths'].add(str(p))
# Earlier focused MedGemma pilot predates UUID-based records.
for p in sorted(ROOT.rglob('modal_calls.jsonl')):
 data=p.read_bytes();inputs.append({'path':str(p),'sha256':hashlib.sha256(data).hexdigest()});starts={}
 for line in data.decode().splitlines():
  r=json.loads(line);n=r['call_number']
  if r['event']=='start':starts[n]=r
  elif r['event']=='end':dev[digest([starts.get(n),r])]=r
modelstats={}
for v in attempts.values():
 model=v['model'];e=v['events'];s=e.get('start',{});t=e.get('end',{});m=modelstats.setdefault(model,{'unique_attempts':0,'completed_client_seconds':0,'unmatched_starts':0,'client_intervals':[]})
 m['unique_attempts']+=1;m['completed_client_seconds']+=t.get('elapsed_seconds',0);m['unmatched_starts']+=int(not t)
 if s.get('timestamp_utc'):
  a=stamp(s['timestamp_utc']);b=stamp(t['timestamp_utc']) if t.get('timestamp_utc') else NOW
  matching=[app for app in app_states if app['description']==app_names[model] and app['created_dt']<=a<=app['stopped_dt']]
  app=max(matching,key=lambda app:app['created_dt']) if matching else None
  if app:
   b=min(b,app['stopped_dt']);windows[(model,app['app_id'])].append((a,b,app))
  else:errors.append(f'Unmatched deployment for {model} attempt {s.get("attempt_id")}')
  m['client_intervals'].append((a,b))
for model,m in modelstats.items():
 iv=m.pop('client_intervals');m['first_start_utc']=min(a for a,b in iv).isoformat();m['latest_end_or_snapshot_utc']=max(b for a,b in iv).isoformat()
 deployment_windows=[]
 for (name,app_id),intervals in windows.items():
  if name!=model:continue
  first=min(a for a,b,app in intervals);app=intervals[0][2]
  deployment_windows.append({'app_id':app_id,'created_utc':app['created_dt'].isoformat(),'first_request_utc':first.isoformat(),'verified_stopped_utc':app['stopped_dt'].isoformat(),'state':app['state'],'tasks':app['tasks'],'assumed_active_seconds':(app['stopped_dt']-first).total_seconds()})
 m['verified_deployment_windows']=deployment_windows
 m['continuous_window_seconds']=sum(w['assumed_active_seconds'] for w in deployment_windows)
 # Local Nov-4 GPU rates plus deliberately padded CPU/RAM allowance, not live rates.
 m['assumed_allocation_usd_per_hour']=3.1976 if model=='medgemma26' else 1.4984
 m['completed_request_duration_scenario_usd']=m['completed_client_seconds']/3600*m['assumed_allocation_usd_per_hour']
 m['continuous_window_scenario_usd']=m['continuous_window_seconds']/3600*m['assumed_allocation_usd_per_hour']
devseconds=sum(r.get('elapsed_seconds',0) for r in dev.values());devscenario=devseconds/3600*1.4984
pilot_state_path=Path('runs/medgemma2-dev-2026-12-05/modal_apps_after_stop.json')
pilot_data=pilot_state_path.read_bytes();inputs.append({'path':str(pilot_state_path),'sha256':hashlib.sha256(pilot_data).hexdigest()})
pilot_windows=[{'app_id':a['app_id'],'created_at':a['created_at'],'stopped_at':a['stopped_at'],'seconds':(stamp(a['stopped_at'])-stamp(a['created_at'])).total_seconds()} for a in json.loads(pilot_data) if a['description']=='radarena-medgemma2']
pilot_window_seconds=sum(a['seconds'] for a in pilot_windows)
requestscenario=devscenario+sum(m['completed_request_duration_scenario_usd'] for m in modelstats.values());continuous=pilot_window_seconds/3600*1.4984+sum(m['continuous_window_scenario_usd'] for m in modelstats.values())
report={'snapshot_utc':NOW.isoformat(),'scope':'Offline local trace accounting; not provider invoice or available-credit verification','historical_project_cap_usd':10,'openrouter':{'raw_completed_accounted_sum_usd':raw,'deduplicated_accounted_usd':accounted,'unique_started_calls':len(calls),'unknown_cost_completed_calls':unknown,'incomplete_reserved_calls':incomplete,'by_start_date_usd':dict(bydate),'deduplication':'SHA256 of canonical full start event; merge copied end events and choose maximum charge. Starts without ends retain reserve. Cached historical costs remain conservatively accounted.'},'modal':{'rate_source':'docs/STRONGER_MODELS_AND_MODAL.md local Nov-4 planning rates; NOT freshly verified','rate_assumption':'L4 0.7992/h; A100-80GB 2.4984/h; add padded CPU/RAM allowance 0.6992/h (4x local illustrative 1-core/16GiB overhead 0.1748/h).','deduplication':'Collect attempt UUID across copied directories; earlier modal_calls pilot canonical start+end digest. Qwen collection excluded because OpenRouter.','by_model':modelstats,'earlier_medgemma_pilot_unique_completed_attempts':len(dev),'earlier_medgemma_pilot_client_seconds':devseconds,'earlier_medgemma_pilot_verified_deployment_windows':pilot_windows,'earlier_medgemma_pilot_deployment_seconds':pilot_window_seconds,'completed_client_duration_scenario_usd':requestscenario,'continuous_first_to_last_window_scenario_usd':continuous,'warning':'Client durations include startup/queue/network and are not exact billable duration. Completed-duration scenario misses startup retry loops, unmatched calls, idle, deployment/build/storage. Stop-bounded scenario sums first recorded request through verified stop for each distinct app ID, excludes verified stopped gaps, but omits activity before first recorded request; neither is a proven invoice bound.'},'remaining_envelope':{'before_modal_usd':10-accounted,'after_completed_duration_scenario_usd':10-accounted-requestscenario,'after_continuous_window_scenario_usd':10-accounted-continuous,'certified_new_spend_usd':0,'reason':'No positive guaranteed headroom is established by local logs alone; unknown startup/idle/build/storage and any other account use remain unreconciled. Scenario balances are planning estimates, not verified funds.'},'parse_errors':errors,'input_snapshots':inputs}
stem.with_suffix('.json').write_text(json.dumps(report,indent=2)+'\n')
md=f'''# Experiment budget audit\n\nSnapshot: {NOW.isoformat()}. Offline only; no inference, deployment or provider account query.\n\n- Historical project cap: $10.\n- OpenRouter: ${accounted:.4f} deduplicated conservative accounting ({len(calls)} unique starts), versus ${raw:.4f} before deduplication. Unknown/interrupted calls retain reserves; cached historical charges can overstate new spending.\n- Modal completed-client-duration planning scenario: ${requestscenario:.4f}, including the earlier MedGemma pilot.\n- Modal deployment/stop-bounded planning scenario: ${continuous:.4f}; this sums first-request-to-verified-stop windows separately by app ID and excludes stopped gaps.\n- Remaining before Modal: ${10-accounted:.4f}; after the two Modal scenarios: ${10-accounted-requestscenario:.4f} and ${10-accounted-continuous:.4f}.\n- **Verified spendable balance: unknown. No positive guaranteed allowance can be certified from these logs.**\n\nModal scenarios use dated local GPU prices plus a padded CPU/RAM allowance. They are not invoices or proven upper/lower bounds. Deployment builds, storage, pre-request startup loops, unlogged activity and other account usage remain unknown. Credits/payment fees are not inferred. The saved Modal app listing confirms all listed apps stopped with zero tasks. The earlier pilot additionally uses five verified full deployment lifetimes (1,067 seconds total), conservatively charging pre-request time as well. The unmatched old MedGemma26 request is bounded at its deployment stop (2026-12-06 05:15:06 UTC); the retry deployment is separate (05:31:45–05:42:20 UTC). App creation timestamps can precede worker allocation by hours and are not charged as GPU runtime.\n\nReproduce from the project root with `python3 reports/experiment_budget_audit_method_2026-12-05.py`. The JSON records source hashes, model durations, date totals and assumptions. OpenRouter copied traces are deduplicated by canonical full start-event SHA256; Modal copied attempts by attempt UUID. This preserves distinct real calls even when prompts match.\n'''
stem.with_suffix('.md').write_text(md)
print(json.dumps({'openrouter_usd':accounted,'modal_completed_scenario_usd':requestscenario,'modal_continuous_scenario_usd':continuous,'remaining_before_modal':10-accounted,'remaining_completed_scenario':10-accounted-requestscenario,'remaining_continuous_scenario':10-accounted-continuous,'unknown_calls':unknown,'incomplete_or':incomplete,'modal_models':modelstats},indent=2))
