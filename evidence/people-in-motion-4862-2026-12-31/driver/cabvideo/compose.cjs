// SPDX-License-Identifier: GPL-3.0-or-later
// In cabvideo run node replay.mjs, then node compose.cjs.
const {createCanvas,loadImage,GlobalFonts}=require('@napi-rs/canvas');
const {spawn}=require('node:child_process'),fs=require('node:fs'),{once}=require('node:events');
process.chdir(__dirname);
for(const file of ['400Regular','700Bold']) GlobalFonts.registerFromPath('/usr/share/fonts/truetype/artifacts/inter/Inter_'+file+'.ttf','Inter');
const canvas=createCanvas(864,1536),c=canvas.getContext('2d');
const ink='#0f1921',white='#f4f9fa',light='#bfd1db',bar='#192834',tags=['before','after'],tones=['#ffbc87','#83e3cf'];
const traces=tags.map(t=>require('./'+t+'.json'));
function rect(x,y,w,h,col){c.fillStyle=col;c.fillRect(x,y,w,h)}
function txt(str,x,y,n,col=white,bold=false,align='left'){
 c.font=(bold?'700 ':'400 ')+n+'px Inter';c.fillStyle=col;c.textAlign=align;c.textBaseline='middle';c.fillText(str,x,y);
}
function line(points,color,width){
 c.beginPath();for(const [x,y] of points)c.lineTo(x,y);c.lineWidth=width;c.lineCap='round';c.lineJoin='round';c.strokeStyle=color;c.stroke();
}
function dot(x,y,r,color){c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.fillStyle=color;c.fill()}
async function draw(i){
 rect(0,0,864,1536,ink);
 txt('1904    /    The driver’s breathing',30,44,33,white,true);
 txt(i<31?'AT REST':i<61?'STARTING':i<151?'MOVING':i<181?'STOPPING':'AT REST',834,44,24,light,true,'right');
 for(const j of [0,1]){
  const tag=tags[j],t=traces[j],color=tones[j],peak=Math.max(...t.map(v=>v.step));
  c.save();c.translate(0,88+690*j);
  rect(0,0,864,66,bar);
  txt(tag.toUpperCase(),30,33,29,color,true);
  txt('Peak change   '+peak.toFixed(4)+'° per frame',834,33,26,white,false,'right');
  c.drawImage(await loadImage(tag+'/'+i+'.jpg'),0,66);
  let [x,y]=t[i].shoulder;x=432*(1+x);y=66+224*(1-y);
  line([[x,y],[664,y],[682,y-18]],ink,2);
  dot(x,y,12,ink);dot(x,y,8,color);
  txt('Left shoulder',834,y-28,22,ink,true,'right');
  c.translate(0,514);
  rect(0,0,864,176,'#111f2a');
  const X=k=>110+718*k/240,Y=d=>102-72*d;
  for(const d of [.7,0,-.7]){
   line([[X(0),Y(d)],[X(240),Y(d)]],d?'#2d414e':'#405462',1.5);
   txt(d===0?'0°':(d>0?'+':'−')+'0.7°',87,Y(d),20,light,false,'right');
  }
  for(const [k,label] of [[31,'START'],[151,'STOP']]){
   c.setLineDash([5,6]);line([[X(k),43],[X(k),158]],'#8096a0',1.5);c.setLineDash([]);
   txt(label,X(k),22,19,light,true,'center');
  }
  txt('Clavicle roll',828,22,20,light,false,'right');
  const pts=t.map((v,k)=>[X(k),Y(v.roll)]);
  line(pts,color+'70',3.8);
  if(i>0)line(pts.slice(0,i+1),color,4.6);
  line([[X(i),44],[X(i),159]],'#ffffff88',2);dot(...pts[i],10,ink);dot(...pts[i],7,color);dot(...pts[i],3,white);
  c.restore();
 }
 txt('WebGL    /    30 fps    /    '+(i/30).toFixed(2)+' s',432,1502,24,light,false,'center');
}
(async()=>{
 if(process.argv[2]){await draw(42);fs.writeFileSync('sample.png',canvas.toBuffer('image/png'));return}
 const p=spawn('ffmpeg',['-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','864x1536','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart','-an','Chicago_4D_Driver.mp4'],{stdio:['pipe','ignore','inherit']});
 for(let i=0;i<=240;i++){
  await draw(i);
  if(!p.stdin.write(canvas.data()))await once(p.stdin,'drain');
 }
 p.stdin.end();const [status]=await once(p,'exit');process.exitCode=status;
})();
