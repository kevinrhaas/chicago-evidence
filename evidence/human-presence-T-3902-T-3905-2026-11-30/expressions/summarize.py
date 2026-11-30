from pathlib import Path
from PIL import Image, ImageDraw, ImageChops, ImageFont
import hashlib, json, math

base=Path(__file__).resolve().parent
p=base/'captures'
r=json.loads((p/'proof.json').read_text())
font_path='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
try:
    font=ImageFont.truetype(font_path,15)
    small=ImageFont.truetype(font_path,13)
except OSError:
    font=small=ImageFont.load_default()
summary=[]
def wrapped(draw,text,width):
    lines=[]; line=''
    for word in text.split():
        candidate=(line+' '+word).strip()
        if line and draw.textbbox((0,0),candidate,font=small)[2]>width:
            lines.append(line); line=word
        else: line=candidate
    return lines+[line]
for c in r['configs']:
    poses=c['captures']; phone=c.get('phone',False)
    tilew,tileh=(390,570) if phone else (430,540)
    cols=min(4,len(poses)); rows=math.ceil(len(poses)/cols); head=102
    sheet=Image.new('RGB',(tilew*cols,tileh*rows+head),'#eeeeee')
    draw=ImageDraw.Draw(sheet)
    heading=f"NEW actual-app capture | {r['sourceHead'][:10]} | {c['tag'].title()} / {c['key']}"
    sub=f"Run started {r['capturedAt']} | Native 1904 town. Diagnostic scene/routine/life/clip clocks held; original actors and lights."
    y=8
    for line in wrapped(draw,heading,sheet.width-20)+wrapped(draw,sub,sheet.width-20):
        draw.text((10,y),line,fill='black',font=small); y+=17
    for i,q in enumerate(poses):
        im=Image.open(p/q['file']).convert('RGB'); w,h=im.size
        box=(0,int(h*.04),w,int(h*.98)) if phone else (int(w*.25),int(h*.035),int(w*.75),int(h*.985))
        crop=im.crop(box); crop.thumbnail((tilew-6,tileh-38))
        x=(i%cols)*tilew+(tilew-crop.width)//2; y=head+(i//cols)*tileh+34
        sheet.paste(crop,(x,y))
        label=q['requested']
        if not q['state']['admitted'] and label not in ['neutral','indifferent']:
            label+=' (jaw/lid fallback)'
        draw.text(((i%cols)*tilew+8,head+(i//cols)*tileh+8),label,fill='black',font=font)
    sheet.save(p/f"{c['tag']}-{c['key']}-contact.jpg",quality=92)
    first,last=poses[0],poses[-1]
    neutral_diff=None
    if first['requested']=='neutral' and last['requested']=='indifferent':
        before=Image.open(p/first['file']).convert('RGB'); after=Image.open(p/last['file']).convert('RGB')
        delta=ImageChops.difference(before,after)
        red,green,blue=delta.split()
        any_channel=ImageChops.lighter(ImageChops.lighter(red,green),blue)
        neutral_diff={'pixelIdentical':delta.getbbox() is None,'bounds':delta.getbbox(),
            'changedPixels':sum(any_channel.histogram()[1:]),'pixels':before.width*before.height,
            'maximumChannelDelta':max(hi for lo,hi in delta.getextrema())}
    frames=[]
    for q in poses:
        weights=[w for skin in q['skins'] for w in skin['weights']]+q['state']['weights']
        smile_last=all(skin['targets'].get('chiSmile')==max(skin['targets'].values()) for skin in q['skins'] if 'chiSmile' in skin['targets'])
        expect_admission=c['detail'] in ['full','balanced'] and q['requested'] not in ['neutral','indifferent']
        frames.append({'pose':q['requested'],'admitted':q['state']['admitted'],'poolBytes':q['pool']['bytes'],
            'driverDraws':q['appStats']['drawCalls'],'rendererCalls':q['appStats']['rendererCalls'],
            'sceneWithinAppBudget':q['appStats']['withinBudget'],'programErrors':q['programErrors'],'contextLost':q['contextLost'],
            'finiteWeights':all(math.isfinite(w) for w in weights),'meshesUnchanged':q['meshCount']==c['base']['meshCount'],
            'chiSmileLast':smile_last,'expressionError':q['state'].get('error'),'expectedAdmission':q['state']['admitted']==expect_admission,
            'withinExpressionCaps':q['pool']['bytes']<=q['pool']['max_bytes'] and q['pool']['heads']<=q['pool']['max_heads']})
    summary.append({'person':c['tag'],'config':c['key'],'profile':c['profile'],'lod':c['base']['lod'],'frames':frames,
        'skinVertices':[s['vertices'] for s in c['base']['sourceSkins']],
        'maximumPoolBytes':max(q['pool']['bytes'] for q in poses),'maximumCpuBytes':max(q['pool']['cpu_bytes'] for q in poses),
        'maximumGpuBytes':max(q['pool']['gpu_bytes'] for q in poses),'maxBytes':first['pool']['max_bytes'],
        'actualMaxTextureSize':first['actualMaxTextureSize'],'maxTextureSizeEstimated':first['pool']['max_texture_size_estimated'],
        'neutralSourceGeometryRestored':[s['geometry'] for s in c['base']['sourceSkins']]==[s['geometry'] for s in last['skins']],
        'neutralTargetNamesRestored':[s['targets'] for s in c['base']['sourceSkins']]==[s['targets'] for s in last['skins']],
        'finalPoolBytes':last['pool']['bytes'],'neutralImageDifference':neutral_diff,
        'sourceHandsReport':c['base']['sourceHandsReport'],'clothAtActorCapture':c['base']['cloth']})
worker=[]
for x in r.get('workerObservations',[]):
    events=x.get('events',[])
    replies=[e for e in events if e['kind']=='cloth-reply']
    shows=[e for e in events if e['kind']=='actor-before-show']
    worker.append({'profile':x['profile'],'nativePoolStats':x['cloth'],
        'nativeWorkerReplies':len(replies),'successfulNativeReplies':sum(e['ok'] is True for e in replies),
        'repliesWithPlainHandsReport':sum(bool(e['plainHandsReports']) for e in replies),
        'actorBeforeShowObservations':len(shows),'actorsWithReportBeforeShow':sum(e['sourceHandsReport'] is not None for e in shows),
        'nonemptyClosedGloveReports':sum(bool(h.get('closed')) for e in replies for h in e['plainHandsReports']),
        'observerErrors':[e for e in events if e['kind'] in ['cloth-worker-error','show-observation-unavailable']]})
out={k:r.get(k) for k in ['freshCapture','recoveredOldBundle','sourceHead','sourceTree','build','origin','capturedAt','completedAt','phoneBoot','modules','servedModules','servedHumanAssets','errors','failures','limitations']}
out.update({'configurations':len(summary),'captureCount':sum(len(c['frames']) for c in summary),'summary':summary,'workerObservations':worker})
frozen_assets=json.loads((base/'published-human-assets.json').read_text())['files']
observed_assets=r.get('servedHumanAssets',{})
phone=r.get('phoneBoot')
out['checks']={
    'allFrameFlags':all(f['finiteWeights'] and f['meshesUnchanged'] and f['chiSmileLast'] and f['expectedAdmission'] and f['withinExpressionCaps'] and not f['expressionError'] and not f['programErrors'] and not f['contextLost'] for c in summary for f in c['frames']),
    'allBaselineRestored':all(c['neutralSourceGeometryRestored'] and c['neutralTargetNamesRestored'] and c['finalPoolBytes']==0 for c in summary),
    'allFrozenModulesMatchSource':all(v['source']==v['published'] for v in r['modules'].values()),
    'allObservedModulesMatchFrozen':all(r['modules'][k]['published']==v for k,v in r.get('servedModules',{}).items()),
    'allObservedHumanAssetsMatchFrozen':all(frozen_assets.get(k.removeprefix('/4d/'),{}).get('sha256')==v for k,v in observed_assets.items()),
    'freshPhoneLightFloor':None if phone is None else phone['bootDetail']=='light' and phone['detail']=='light' and phone['inputDetailPreference'] is None and phone['pool']['bytes']==0 and phone['pool']['heads']==0,
    'zeroPageWebglHttpErrors':not r['errors']['page'] and not r['errors']['webgl'] and not r['errors']['http'],
    'onlyKnownNarrationRequestFailure':all(x['url']=='https://pub-f67d07c4cd6144e9b478b7f268f5495d.r2.dev/narration/index.json' for x in r['errors']['requests'])
}
(p/'summary.json').write_text(json.dumps(out,indent=2)+'\n')
sha=lambda q:hashlib.sha256(q.read_bytes()).hexdigest()
manifest={'freshCapture':True,'sourceHead':r['sourceHead'],'sourceTree':r['sourceTree'],'proofSha256':sha(p/'proof.json'),
    'summarySha256':sha(p/'summary.json'),'captures':[],'contacts':{q.name:sha(q) for q in sorted(p.glob('*-contact.jpg'))},
    'workflow':{q.name:sha(q) for q in [base/'capture-town.mjs',base/'summarize.py',base/'capture.log',base/'publish.log',base/'frozen-modules.json',base/'publication.json',base/'published-human-assets.json']}}
manifest['additionalEvidence']={q.name:sha(q) for q in [base/'native-worker-observation.json'] if q.exists()}
for c in r['configs']:
    for q in c['captures']:
        f=p/q['file']; manifest['captures'].append({'file':f.name,'sha256':sha(f),'metadataSha256':sha(p/(f.name+'.json'))})
(p/'artifact-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps({'captures':out['captureCount'],'configurations':out['configurations'],
    'allFrameFlags':all(f['finiteWeights'] and f['meshesUnchanged'] and f['chiSmileLast'] and f['expectedAdmission'] and f['withinExpressionCaps'] and not f['expressionError'] and not f['programErrors'] and not f['contextLost'] for c in summary for f in c['frames']),
    'allRestored':all(c['neutralSourceGeometryRestored'] and c['neutralTargetNamesRestored'] and c['finalPoolBytes']==0 for c in summary),
    'worker':worker,'errors':{k:len(v) for k,v in r['errors'].items()},'failures':r['failures'],
    'summarySha256':manifest['summarySha256'],'manifestSha256':sha(p/'artifact-manifest.json')},indent=2))
for c in summary:
    print(c['person'],c['config'],'bytes',c['maximumPoolBytes'],'CPU',c['maximumCpuBytes'],'GPU',c['maximumGpuBytes'],'restored',c['neutralSourceGeometryRestored'],'final',c['finalPoolBytes'])
