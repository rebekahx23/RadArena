import json, re, glob, time
h100 = 0.001097 + 8 * 0.0000131 + 64 * 0.00000222
jobs = {}
for f in glob.glob('job_*.log'):
    ts = [int(x) for x in re.findall(r't=(\d+)s', open(f).read())] + [int(float(x)) for x in re.findall(r'"s": ([0-9.]+)', open(f).read())]
    if ts: jobs[f[4:-4]] = round((max(ts) + 30) * h100, 2)
cpu_runs = len(glob.glob('cpu_*.log')) + 3
out = {'method': 'H100 container-seconds from logs (+30 s load) x list rate; running jobs counted to their last logged second',
       'jobs_usd': jobs, 'cpu_usd_est': round(cpu_runs * 0.01, 2), 'total_replication_usd_est': round(sum(jobs.values()) + cpu_runs * 0.01, 2),
       'cap_usd': 30, 'prior_part3_usd': 8.21}
json.dump(out, open('spend_rep.json', 'w'), indent=1); print(out['total_replication_usd_est'], len(jobs))
