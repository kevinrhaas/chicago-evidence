from pathlib import Path
from collections import Counter,defaultdict
import csv,json,sys,statistics
p=Path(__file__).resolve().parent
out=p/'QA';out.mkdir(exist_ok=True)
source=list(csv.DictReader((p/'../final/review.csv').open()))
bykey=defaultdict(list)
for i,row in enumerate(source,1):
 hz=int(row['hz']);k=row['asset'],hz
 bykey[k].append((row['foot'],round(hz*float(row['start_s'])),round(hz*float(row['end_s'])),f'C{i:04}',row))
def load(f):return json.loads(f.read_text())
def table(file,rows,keys=None):
 with (out/file).open('w') as fp:
  w=csv.DictWriter(fp,keys or rows[0].keys());w.writeheader();w.writerows(rows)
def grouped(frames,side,hz):
 # Recalculate on exactly 1.0..4.0 s, never using pre-roll or review padding.
 group=None;groups=[]
 for t in range(hz+1,4*hz+1):
  r=frames[t][side];d=r['travel_m'];phase=r['interval']
  if d==None:
   group=None;continue
  if group is None or (phase!=group['phase'] or phase=='transition'):
   group=dict(side=side,start=t-1,end=t,phase=phase,total_m=0)
   groups.append(group)
  group['end']=t;group['total_m']+=d
 return [g for g in groups if g['total_m']>0.010]
def label(frames,side,a,b):
 seq=[frames[t][side] for t in range(a,b+1)];labels=[r['phase'] for r in seq]
 if set(labels)=={'near_swing'}: return 'swing'
 if set(labels)=={'loaded'}: return 'planted'
 if labels==['near_swing','impact'] and seq[-1]['cycle']<seq[0]['cycle']:return 'landing'
 if labels==['push_off','near_swing']:return 'release'
 return 'ambiguous'
def ids(rows):return '|'.join(row['id'] for row in rows)
def convert(frames,s,a,b):
 seq=[frames[t][s] for t in range(a+1,b+1)]
 paired=[r['travel_m'] for r in seq if r['travel_m'] is not None]
 # Report missing support as blank, never as zero. A small unpaired tail can
 # alter the segment's scope without losing its >10 mm core.
 return len(paired),round(1000*sum(paired),6) if paired else ''
def overlap(x,ys):
 return [y for y in ys if y['side']==x['side'] and min(x['end'],y['end'])>max(x['start'],y['start'])]
def relation(x,m):
 if not m:return 'missing'
 if len(m)>1:return 'multiple'
 return 'exact' if (x['start'],x['end'])==(m[0]['start'],m[0]['end']) else 'boundary_shift'
def screenshot(folder,k,hz):
 return str(Path(folder.name)/f'{k-hz:04}.jpg')
def event(folder,asset,hz,entry,other,frames,cpu,source):
 matches=overlap(entry,other);a,b,s=entry['start'],entry['end'],entry['side']
 original=label(cpu,s,a,b);actual=label(frames,s,a,b)
 n,d=convert(frames,s,a,b);cpu_n,cpu_d=convert(cpu,s,a,b)
 beyond=bool(d!='' and d>10)
 if source:
  if not matches or not beyond:verdict='threshold_miss'
  elif actual==original and all(m['label']==original for m in matches): verdict=original
  elif n<b-a and all(m['label']==original for m in matches):verdict=original
  else:verdict='ambiguous'
 else:verdict=actual
 measured=[frames[i][s] for i in range(a,b+1)]
 low=min(1000*x['min_m'] for x in measured)
 paired_low=[i for i in range(a+1,b+1) if max(frames[i][s]['min_m'],frames[i-1][s]['min_m']) < 0 and frames[i][s]['travel_m'] is not None]
 paired_travel=1000*sum(frames[i][s]['travel_m'] for i in paired_low)
 peak=1000*max((r['travel_m'] for r in measured[1:] if r['travel_m']!=None),default=0)
 return dict(id=entry['id'],asset=asset,hz=hz,foot=s,start_frame=a,end_frame=b,start_s=round(a/hz,6),end_s=round(b/hz,6),source_phase=entry['phase'],cpu_class=original,metal_window_class=actual,
  cpu_pairs=cpu_n,metal_pairs=n,cpu_mm=cpu_d,metal_mm=d,match=relation(entry,matches),counterparts=ids(matches),classification=verdict,
  min_metal_y_mm=round(low,5),max_metal_step_mm=round(peak,5),intervals_both_ends_below_plane=len(paired_low),
  proximity_travel_on_those_intervals_mm=round(paired_travel,5),
  visual_review='pending',start_image=screenshot(folder,a,hz),end_image=screenshot(folder,b,hz))
def parse(folder):
 data=load(folder/'measurement.json')
 stat=load(folder/'summary.json');asset,hz=stat['asset'],stat['hz']
 ref=load(p/'../final'/f'{asset}-{hz}.json')
 frames={round(r['t']*hz):r for r in data['trace']['frames']}
 cpu={round(r['t']*hz):r for r in ref['frames']}
 seen=[x for x in data['shots'] if .99999<=x['t']<=4.00001]
 runs=list(range(hz,hz*4+1))
 assert [round(r['t']*hz) for r in seen]==runs
 assert len(cpu)==len(runs)
 assert not data['errors'] and data['glError']==0 and data['visible']=='visible'
 assert 'Metal Renderer: Apple M5 Max' in data['gpu']
 assert len(list(folder.glob('*.jpg')))==len(runs)
 assert all((folder/f'{j:04}.jpg').is_file() for j in range(len(runs)))
 sourceEvents=[];drawnEvents=[];flags=bykey[(asset,hz)]
 for s in ('l','r'):
  for row in grouped(cpu,s,hz):
   match=[f for f in flags if f[:3]==(s,row['start'],row['end'])]
   assert len(match)==1
   _,_,_,key,fixture=match[0];assert abs(float(fixture['total_mm'])-1000*row['total_m'])<.00001
   sourceEvents.append({**row,'id':key,'label':label(cpu,s,row['start'],row['end'])})
  for i,row in enumerate(grouped(frames,s,hz),1):
   drawnEvents.append({**row,'id':f'M-{asset}-{hz}-{s}{i:02}','label':label(frames,s,row['start'],row['end'])})
 assert len(sourceEvents)==len(flags)
 sourceRows=[event(folder,asset,hz,e,drawnEvents,frames,cpu,True) for e in sourceEvents]
 metalRows=[event(folder,asset,hz,e,sourceEvents,frames,cpu,False) for e in drawnEvents]
 delta=pairMiss=phaseMiss=loadMiss=height=vertex=loaded=cpuMax=cycleError=0
 loadedCount=0;differences=[]
 for i in runs:
  for side in ['l','r']:
   a,b=cpu[i][side],frames[i][side]
   cycleError=max(cycleError,abs(a['cycle']-b['cycle']))
   paired=(a['travel_m'] is None)!=(b['travel_m'] is None)
   phaseChanged=a['interval']!=b['interval']
   if paired:pairMiss+=1
   if phaseChanged:phaseMiss+=1
   if paired or phaseChanged:
    if 'loaded' in (a['interval'],b['interval']):loadMiss+=1
    differences.append(dict(asset=asset,hz=hz,frame=i,side=side,cpu=a['interval'],metal=b['interval'],cpu_min_mm=round(1000*a['min_m'],5),metal_min_mm=round(1000*b['min_m'],5),support_changed=paired))
   if a['travel_m']!=None and b['travel_m']!=None:delta=max(delta,1000*abs(a['travel_m']-b['travel_m']))
   if i>hz and b['interval']=='loaded' and b['travel_m']!=None:
    loaded=max(loaded,b['travel_m']*1000);loadedCount+=1
   height=max(height,1000*abs(a['min_m']-b['min_m']))
   for part in a['lowest']:
    x,y=a['lowest'][part],b['lowest'][part]
    if x['mesh']==y['mesh'] and x['vertex']==y['vertex']:vertex=max(vertex,1000*max(abs(x[k]-y[k]) for k in 'xyz'))
 seq=dict(asset=asset,hz=hz,frames=len(runs),seconds=round(stat['elapsedSeconds'],4),playback=round(stat['speed'],6),p50_ms=round(stat['medianMs'],2),max_ms=round(stat['maxMs'],2),cpu_events=len(sourceEvents),metal_events=len(drawnEvents),phase_error=round(cycleError,9),pair_mismatch=pairMiss,interval_mismatch=phaseMiss,loaded_mismatch=loadMiss,max_paired_delta_mm=round(delta,6),max_height_delta_mm=round(height,6),max_same_vertex_xyz_delta_mm=round(vertex,6),loaded_count=loadedCount,max_loaded_mm=round(loaded,6),controls='pass',status='automated',directory=folder.name)
 return seq,sourceRows,metalRows,differences
stats=[];allsource=[];alldrawn=[];gaps=[]
for file in sorted(p.glob('*-*/complete.txt')):
 try: stat,rows1,rows2,diff=parse(file.parent)
 except Exception as e:
  print('INVALID',file.parent.name,e);continue
 stats.append(stat);allsource.extend(rows1);alldrawn.extend(rows2);gaps.extend(diff)
allsource.sort(key=lambda row:row['id'])
assert len(set(row['id'] for row in allsource))==len(allsource)
table('replays.csv',stats)
table('cpu-event-verdicts.csv',allsource)
table('metal-events.csv',alldrawn)
extra=[r for r in alldrawn if r['match']=='missing']
table('metal-only-events.csv',extra,alldrawn[0].keys())
if gaps:table('threshold-disagreements.csv',gaps)
print('recordings',len(stats),'samples',sum(x['frames'] for x in stats),'missing',105-len(stats))
for name,rows in [('cpu',allsource),('metal',alldrawn),('extras',extra)]:print(name,len(rows),dict(Counter(r['classification'] for r in rows)),dict(Counter(r['match'] for r in rows)))
print('pair changes',sum(s['pair_mismatch'] for s in stats),'phase changes',sum(s['interval_mismatch'] for s in stats),'loaded changes',sum(s['loaded_mismatch'] for s in stats))
print('speed',min(s['playback'] for s in stats),max(s['playback'] for s in stats))
print('max phase error',max(s['phase_error'] for s in stats),'max loaded mm',max(s['max_loaded_mm'] for s in stats),'max height delta',max(s['max_height_delta_mm'] for s in stats))
