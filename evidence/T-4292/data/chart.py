import json, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
b=json.load(open('/tmp/shots/before.json')); a=json.load(open('/tmp/shots/after.json'))
def fig(path, w, h, fs):
    plt.rcParams.update({'font.size':fs})
    f,ax=plt.subplots(figsize=(w,h),dpi=100)
    for i,k in enumerate(['fire1','fire2','fire3']):
        t=[s[0] for s in b[k]['series']]; ax.plot(t,[s[2] for s in b[k]['series']],color='#c0392b',alpha=.9,lw=2,label='before (dev)' if i==0 else None)
        t=[s[0] for s in a[k]['series']]; ax.plot(t,[s[2] for s in a[k]['series']],color='#1f6f8b',alpha=.9,lw=2,label='after (this PR)' if i==0 else None)
    ax.set_xlabel('seconds on the 1871 fire route (modelled crowd, 3 walks)'); ax.set_ylabel('face pages uploaded again')
    ax.set_title('Sharp face pages re-uploaded in a dense crowd'); ax.grid(alpha=.3); ax.legend(loc='upper left')
    f.tight_layout(); f.savefig(path); plt.close(f)
fig('/tmp/shots/out/chart-desktop.png',12.8,6,13)
fig('/tmp/shots/out/chart-phone.png',3.9,7.8,9)
