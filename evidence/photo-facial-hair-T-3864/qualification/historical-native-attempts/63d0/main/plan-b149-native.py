"""Price all 32 original partitions from the retained Q3 native timings."""
from pathlib import Path
import collections,heapq,json,statistics
w=Path('work/facial-hair-eyelids-3864');c=json.loads((w/'step-catalog.json').read_text())
assert len(c['steps'])==1480 and c['allPreviousCommandKindIdentitiesRetained']
key=lambda r:(r['kind'],r['command'].strip(),r['label'])
samples=collections.defaultdict(list)
for folder in [w/'superseded-c829-by-devb149',Path('/workspace/work/photo-qual-a/chicago/4d/work/facial-hair-eyelids-3864/superseded-c829-by-devb149')]:
    for p in folder.glob('native-*-timings.tsv'):
        for line in p.read_text().splitlines():
            sec,kind,command,label=line.split('\t',3)
            samples[(kind,command.strip(),label)].append(float(sec))
cost={key(r):statistics.median(samples[key(r)])if samples[key(r)]else 90. for r in c['steps']}
common=sum(cost[key(r)]for r in c['steps']if r['every_part'])
def price(scope,jobs):
    k,n=map(int,scope.split('/'));loads=[0.]*jobs
    for r in c['steps']:
        if not r['every_part']and(r['ordinal']-1)%n==k-1:heapq.heapreplace(loads,loads[0]+cost[key(r)])
    return round(common+max(loads)+12,2)
drape=[r for r in c['steps']if'test_human_drape.mjs'in r['command']];assert len(drape)==1
quiet=f"{(drape[0]['ordinal']-1)%32+1}/32";assert price(quiet,1)<550
scopes={f'{k}/32'for k in range(1,33)};scopes.remove(quiet)
rows=[{'scope':quiet,'lane':'main','jobs':1,'estimatedSeconds':price(quiet,1)}];loads={'main':0.,'aux':0.}
for scope in sorted(scopes,key=lambda s:price(s,3),reverse=True):
    costs={lane:price(scope,jobs)for lane,jobs in [('main',3),('aux',2)]}
    possible=[lane for lane in loads if costs[lane]<540];assert possible,(scope,costs)
    lane=min(possible,key=lambda l:loads[l]+costs[l])
    rows.append({'scope':scope,'lane':lane,'jobs':3 if lane=='main'else 2,'estimatedSeconds':costs[lane]});loads[lane]+=costs[lane]
assert{r['scope']for r in rows}=={f'{k}/32'for k in range(1,33)}
plan={'sourceTree':c['source_tree'],'declarations':len(c['steps']),'allPrevious1478CommandKindIdentitiesRetained':True,'exactIncomingStrengthenedWalkLabelRenames':c['exactIncomingStrengthenedWalkLabelRenames'],'parts':rows,'capSeconds':600,'quietFirst':quiet,'reason':'All32 original unchanged residue scopes provide margin below the original600-second local cap after incoming dev adds two declarations and strengthens the original walk checks. Timing estimates route work only; every original command and assertion still executes with required readers/base. The original drape scope runs first alone; no local browser or server competes with qualification.','timingEstimatesAreNotProof':True,'estimatedPostQuietLaneSeconds':loads,'unmeasuredNewOriginalSteps':[r['label']for r in c['steps']if not samples[key(r)]]}
(w/'qualification-plan.json').write_text(json.dumps(plan,indent=2)+'\n');(w/'NATIVE_16_LANE').write_text('main\n')
print(json.dumps({'declarations':len(c['steps']),'originalScopes':len(rows),'quiet':quiet,'quietEstimatedSeconds':price(quiet,1),'estimatedPostQuietLaneSeconds':loads,'maximumEstimatedScopeSeconds':max(r['estimatedSeconds']for r in rows),'unmeasuredOriginalSteps':len(plan['unmeasuredNewOriginalSteps'])},indent=2))
