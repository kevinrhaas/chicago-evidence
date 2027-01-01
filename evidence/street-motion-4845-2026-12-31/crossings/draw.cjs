const {createCanvas}=require('@napi-rs/canvas'),fs=require('fs');
const W=960,H=458,c=createCanvas(W,1160),ctx=c.getContext('2d'),bg=createCanvas(W,H);
let g=bg.getContext('2d'),seed=741;function rnd(){seed=seed*16807%2147483647;return seed/2147483647}
const x=e=>Math.round(594+e*61),y=n=>Math.round(231+(7.7-n)*61)
function box(X,Y,w,h,color,r=0){g.fillStyle=color;g.beginPath();g.roundRect(X,Y,w,h,r);g.fill()}
function oval(X,Y,w,h,col,ang=0){g.fillStyle=col;g.beginPath();g.ellipse(X,Y,w,h,ang,0,Math.PI*2);g.fill()}
function line(pts,col,w){g.strokeStyle=col;g.lineWidth=w;g.lineJoin='round';g.lineCap='round';g.beginPath();pts.forEach(([X,Y],i)=>i?g.lineTo(X,Y):g.moveTo(X,Y));g.stroke()}
function txt(t,X,Y,size,co,bold=true,right=false){g.fillStyle=co;g.textAlign=right?'right':'left';g.font=(bold?'bold ':'')+size+'px DejaVu Sans';g.fillText(t,X,Y)}
box(0,0,W,H,'#cec3b1');
for(let i=0;i<32;i++)for(let j=0;j<36;j++){let a=Math.floor(rnd()*9);box(226+i*24+(j%2)*12,j*13,23.5,12.6,'rgb('+(222+a)+','+(212+a)+','+(191+a)+')',1.2)}
for(let i=0;i<22;i++)box(-5,i*22,227,21,['#af9273','#b79c7f','#b59b7c','#b49b80'][i%4],1)
for(let i=0;i<22;i++)for(let j=0;j<5;j++){line([[0,i*22+3+j*4],[218,i*22+2+j*4+rnd()*2]],'#92745144',1);if(j<2)oval(200+j*12,9+i*22,1,1.4,'#765937')}
for(let i=0;i<9;i++)box(216,i*60,14,59,'#f0dfc3',1);
for(let i=0;i<12500;i++)box(rnd()*W,rnd()*H,1+rnd()*2,1,'#442b1520')
for(let e of [-2,2])for(let sign of [-1,1]){let X=x(e+sign*.7175);box(X-5,0,11,H,'#20171035');box(X-3,0,7,H,'#776d61');box(X-2,0,2,H,'#d7cdc0');box(X+2,0,1,H,'#5f5146')}
function rider(t,team){g.save();g.translate(x(team.e),y(team.n));g.rotate(team.yaw);g.shadowColor='#3b221b50';g.shadowOffsetX=6;g.shadowOffsetY=5;g.shadowBlur=5;
box(-68,-202,136,356,'#683729',15);g.shadowColor='transparent';box(-59,-185,118,331,'#aa633f',11);box(-66,-173,132,286,'#e3b56e',18);box(-63,-169,126,278,'#b38250',15);
for(let j=0;j<40;j++)box(-59,-163+j*6.6,118,1,'#462e1b4a');
box(-39,-153,78,238,'#744936',12);box(-35,-149,70,229,'#d5ae71',9);box(-30,-145,60,219,'#cc9a56',9);
for(let s of [-1,1]){let a=31*s,b=Math.sin(t*9+s);for(let off of [-1,1]){let leg=b*off;oval(a+off*14,286+leg*17,4,13,'#3b291d');oval(a+off*12,221-leg*15,4,12,'#3b291d')}
line([[a,230],[a+6*Math.cos(t*5+s),202],[a-2,171]],'#32291d',8);oval(a,250,19,50,'#472f21');oval(a+2,247,15,45,s===1?'#885132':'#a06b47');oval(a,277,13,29,'#563a27');oval(a,304+b*2,10,23,'#643e25');oval(a,321+b*2,9,7,'#31251b');line([[a,259],[a-1,299]],'#38261d',6);
for(let k of [-1,1]){oval(a+k*8,296+b*2,3,7,'#291e19',k*.4);line([[a+k*15,148],[a+k*19,267],[a+k*10,314]],'#31251b',2)}
box(a-19,246,38,6,'#342219');box(a-16,268,32,6,'#291c16');box(a-10,312+b*2,20,3,'#1c1816')}
box(-3,148,6,128,'#87613c');oval(-7,129,15,9,'#283137');oval(-7,129,9,10,'#172025');g.restore()}
function figure(p,t,hero,color){g.save();g.translate(x(p.e),y(p.n));g.rotate(p.heading*Math.PI/180);let k=p.waiting||p.id.startsWith('stand')?0:Math.sin(t*11)*12;for(let i of [-1,1]){oval(5*i,i*k,4,7,'#382e28');oval(13*i,-i*k*.55,4,7,'#6b4d31')}
oval(0,1,16,11,hero?color:'#374448');oval(0,0,11,11,'#28241d');oval(-1,-1,7,7,hero?'#f6b950':'#846042');
if(hero){g.beginPath();g.arc(0,0,24,0,2*Math.PI);g.lineWidth=4;g.strokeStyle=color;g.stroke();line([[-5,-30],[0,-35],[5,-30]],color,4)}g.restore()}
let A=['before','after'].map(k=>JSON.parse(fs.readFileSync('crossings/'+k+'.json')).frames);let hist=A.map(frames=>frames.map(f=>f.people.find(i=>i.id==='cross3')));let mx=hist.map(h=>Math.max(...h.filter(Boolean).map(p=>p.off)));console.error(mx);
function render(j){g=ctx;box(0,0,W,1160,'#10292b');txt('1871    /    HORSECAR CROSSING',24,40,23,'#f8e9c9');txt((j/30).toFixed(1)+' s',930,40,22,'#f8e9c9',true,true);
for(let n of [0,1]){let yy=56+524*n,col=n?'#027666':'#b14329',f=A[n][j],p=hist[n][j];box(0,yy,W,58,n?'#15584f':'#663c33');txt(n?'AFTER':'BEFORE',25,yy+38,23,'white');txt('Peak sidestep   '+Math.max(...hist[n].slice(0,j+1).filter(Boolean).map(o=>o.off)).toFixed(2)+' m',930,yy+38,22,'white',true,true);
g.save();g.translate(0,yy+58);g.beginPath();g.rect(0,0,W,H);g.clip();g.drawImage(bg,0,0);for(let o of f.people)if(o.id!=='cross3')figure(o,f.t,false);
let path=hist[n].slice(0,j+1).filter(Boolean).map(k=>[x(k.e),y(k.n)]);line(path,'#fff6dc',11);line(path,col,6);for(let team of f.teams)rider(f.t,team);if(p)figure(p,f.t,true,col);
box(811,H-44,61,3,'#463d34');txt('1 m',881,H-36,17,'#463d34');g.restore()}
txt('Motion diagram   /   Same route, timing and traffic   /   Trial 142',24,1141,19,'#f4e8d6',false)}
if(process.argv[2]==='still'){render(446);fs.writeFileSync('crossing.png',c.toBuffer('image/png'))}else (async()=>{for(let j=240;j<630;j++){render(j);if(!process.stdout.write(c.data()))await new Promise(r=>process.stdout.once('drain',r))}})()
