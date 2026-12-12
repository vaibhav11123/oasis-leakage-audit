import sys, os, urllib.request, concurrent.futures as cf, time
base='https://s3.amazonaws.com/openneuro.org/'
root='/downloads/onh'
budget=float(sys.argv[1]) if len(sys.argv)>1 else 90
t0=time.time()
jobs=[]
for line in open(root+'/t1img_list.txt'):
    p=line.strip()
    if p: jobs.append((p, root+'/img/'+p.replace('/','__')))
for line in open(root+'/t1json_list.txt'):
    p=line.strip()
    if p: jobs.append((p, root+'/json/'+p.replace('/','_')))
def get(job):
    p,dst=job
    if os.path.exists(dst) and os.path.getsize(dst)>1000: return 'skip'
    err=''
    for attempt in range(3):
        try:
            with urllib.request.urlopen(base+p, timeout=60) as f:
                data=f.read()
            tmp=dst+'.part'; open(tmp,'wb').write(data); os.replace(tmp,dst)
            return 'ok'
        except Exception as e:
            err=str(e)
    return 'fail '+p+' '+err
done=0
with cf.ThreadPoolExecutor(max_workers=8) as ex:
    futs={ex.submit(get,j): j for j in jobs}
    for f in cf.as_completed(futs):
        r=f.result(); done+=1
        if r.startswith('fail'): print(r, flush=True)
        if time.time()-t0>budget:
            for x in futs: x.cancel()
            print('BUDGET STOP after', done, flush=True); break
print('finished pass', done, 'in', round(time.time()-t0,1),'s')
