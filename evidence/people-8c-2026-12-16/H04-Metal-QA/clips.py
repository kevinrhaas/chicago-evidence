from pathlib import Path
import csv,subprocess
p=Path(__file__).resolve().parent;qa=p/'QA'
sample_ids=['C1174','C0624','C0617','C0725','C1647','C1333']
extra=list(csv.DictReader((qa/'metal-only-events.csv').open()))
sample_ids.extend(r['id'] for r in extra)
for row in list(csv.DictReader((qa/'cpu-event-verdicts.csv').open()))+extra:
 key=row['id']
 if key not in sample_ids:continue
 hz=int(row['hz']);window=hz//5
 i=max(0,int(row['start_frame'])-hz-window);j=min(3*hz,int(row['end_frame'])-hz+window)
 for label in (['','shoe-only'] if key=='C1333' else ['']):
  base=(p/label/row['start_image']).parent
  target=qa/'examples'/(key+('-isolated' if label else '')+'.mp4')
  if not (base/'complete.txt').exists() or target.exists():continue
  subprocess.run(['ffmpeg','-v','error','-y','-framerate',str(hz)+'/4','-start_number',str(i),'-i',str(base/'%04d.jpg'),'-frames:v',str(j-i+1),'-pix_fmt','yuv420p','-c:v','libx264','-threads','1','-preset','veryfast','-crf','15','-movflags','faststart',str(target)],check=True)
  print(key,label,target.name,target.stat().st_size)
