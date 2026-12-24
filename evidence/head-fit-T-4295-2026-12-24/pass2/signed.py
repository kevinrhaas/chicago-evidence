import json,sys,multiprocessing as mp
sys.path.insert(0,'/home/user/chicago/chicago/4d/tools')
import fit_portrait_face as F
import numpy as np
def run(p):
    pr=json.loads((F.PORTRAITS/f'{p}.json').read_text())
    if pr.get('fit_views'): return p,None
    f=F.fit(p,pr)
    return p,{'names':f['names'],'proj':f['projected'],'obs':f['obs'],'ppm':f['camera']['px_per_m'],'sig':[m['sigma_px'] for m in pr['marks']],'cam':f['camera']}
if __name__=='__main__':
    ps=sorted(x.stem for x in F.PORTRAITS.glob('*.json'))
    with mp.Pool(4) as pool: out=dict(pool.map(run,ps))
    json.dump(out,open('/tmp/h09b/signed.json','w'))
    acc={}
    for p,r in out.items():
        if not r: continue
        n=r['names']; P=np.array(r['proj']); O=np.array(r['obs']); hw=r['ppm']*0.15
        if 'nasion' not in n or 'menton' not in n: continue
        up=P[n.index('nasion')]-P[n.index('menton')]; up/=np.linalg.norm(up); rt=np.array([-up[1],up[0]])
        row=[]
        for k in ('pupil_r','pupil_l','nasion','nose_tip','subnasale','stomion','menton'):
            if k in n:
                d=O[n.index(k)]-P[n.index(k)]
                u=100*d@up/hw; s=100*d@rt/hw; sg=100*r['sig'][n.index(k)]/hw
                row.append(f"{k[:6]} {u:+.1f}/{s:+.1f}(σ{sg:.1f})"); acc.setdefault(k,[]).append((u,s))
        print(p[7:27].ljust(20),' '.join(row))
    for k,v in acc.items():
        a=np.array(v); print(k,'mean up/side',a.mean(0).round(2),'median',np.median(a,0).round(2),'n',len(a))
