import json,sys,copy,multiprocessing as mp
sys.path.insert(0,'/home/user/chicago/chicago/4d/tools')
import fit_portrait_face as F
import numpy as np
def run(arg):
    p,variant=arg
    pr=json.loads((F.PORTRAITS/f'{p}.json').read_text())
    if pr.get('fit_views'): return (p,variant,None)
    q=copy.deepcopy(pr)
    if 'hid' in variant:
        for m in q['marks']:
            if m.get('hidden_by'): m['sigma_px']=m['sigma_px']*4
    if 'w2' in variant: q['prior_widen']=q.get('prior_widen',1)*2
    if 'w4' in variant: q['prior_widen']=q.get('prior_widen',1)*4
    f=F.fit(p,q)
    return (p,variant,{'rms':f['rms_px'],'px_per_m':f['camera']['px_per_m'],'per':f['per_mark_px'],'values':f['values'],'yaw':f['camera']['yaw_deg']})
if __name__=='__main__':
    ps=sorted(x.stem for x in F.PORTRAITS.glob('*.json'))
    jobs=[(p,v) for p in ps for v in ('base','hid','hid+w2','hid+w4')]
    with mp.Pool(4) as pool:
        out={}
        for p,v,r in pool.imap_unordered(run,jobs):
            out.setdefault(p,{})[v]=r; print(p,v,r and r['rms'],flush=True)
    json.dump(out,open('/tmp/h09b/exp.json','w'),indent=1)
