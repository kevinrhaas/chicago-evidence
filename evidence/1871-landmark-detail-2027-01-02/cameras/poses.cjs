const shots = require('./shots.json');

// Additional stands from the registered room polygons, doorway centres and
// furnished route targets. Heights are finished floor heights in plan metres.
// Each pose is [x, z, lookX, lookZ, floor, pitchDegrees].
const extra = {
  gallery: {
    circle: [0.55,-2.15,0,8,5.6,-27],
    circleStage: [0.55,-2.15,0,15,5.6,-9],
    lookingBack: [0.05,5.55,0,-6,0,19],
  },
  palmer: {
    threshold: [0,0.56,0,9,5.2,-8],
    hall: [0.05,-18.35,10,-18.35,10.4,-8],
    lowerLanding: [0.05,-10.15,0,-1.1,0,21],
    upperLanding: [0.05,-0.75,0,-10.15,5.2,-31],
    tables: [0.05,8.55,0,1,5.2,-8],
  },
  sherman: {
    threshold: [-6.5,9,-6.5,16,6,-7],
    tables: [0.05,15.55,12,15.55,6,-10],
    hall: [-3.55,-14.25,-25,-14.25,11.2,-7],
  },
  tremont: {
    threshold: [23.4,9.95,23.4,0,4.6,-6],
    tables: [23.45,0.05,23.45,-8,4.6,-14],
    hall: [-2.55,-14.65,-20,-14.65,8.3,-7],
  },
};
const tours = {
 gallery: {
   circle_pan: {at: 'circle', arc:[-24,24]},
   circle_turn: {at: 'circle', arc:[0,360]},
   aisle: {from:[0,-1,0,15,0,-9], to:[0,3,0,15,0,-9]},
   circle_zoom:{at:'circle', fov:[70,37]},
   circle_offset:{stand:[0.55,-2.15],from:[-0.05,-2.50,0,8,5.6,-27],to:[1.15,-2.50,0,8,5.6,-27]},
 },
 palmer: {
   doorway: {from:[0,0.56,0,9,5.2,-8],to:[0,1.55,0,9,5.2,-8]},
   stair: {from:[0.05,-10.15,0,1,0,18],to:[0.05,-0.75,0,1,5.2,18]},
   hall_turn: {at:'hall',arc:[-90,90]},
 },
 sherman: {
   doorway: {from:[-6.5,9,-6.5,16,6,-7],to:[-6.5,9.95,-6.5,16,6,-7]},
   sidestep: {from:shots.sherman[1].glass,to:shots.sherman[1].step},
   table_pan: {at:'tables', arc:[-30,30]},
 },
 tremont: {
   doorway:{from:[23.4,9.95,23.4,0,4.6,-6],to:[23.4,9.0,23.4,0,4.6,-6]},
   table_turn:{at:'tables',arc:[-90,90]},
 }
};
function sample(house, mode, count, keys) {
 const original=shots[house][1], notes=extra[house]||{}, poses={...original,...notes};
 const m=[], selected=k=>!keys||keys.has(k);
 const add=(key,pose,attr={})=>{
  if(!selected(key)&&!selected(attr.tour))return;
  const [x,z,tx,tz,y,pitch]=pose;
  m.push({key,pose,x,z,y,eye:1.66,pitch,yaw:Math.atan2(tx-x,z-tz)*180/Math.PI, fov:70, ...attr});
 };
 if(['original','still','all'].includes(mode)) for(const [k,p] of Object.entries(original)) add(k,p);
 if(['extra','still','all'].includes(mode)) for(const [k,p] of Object.entries(notes))add(k,p);
 if(['motion','all'].includes(mode))for(const [tour,v] of Object.entries(tours[house]||{})){
   for(let i=0;i<count;i++){
     const interp=([a,b])=>a+(b-a)*i/(count-1);
     const p=v.at?poses[v.at]:v.from.map((x,j)=>interp([x,v.to[j]]));
     if(tour==='stair')p[4]=5.2/30*Math.min(30,Math.max(0,Math.floor((p[1]+9.8)/0.3)+1));
     const [x,z,a,b]=p;
     add(tour+'-'+String(i).padStart(3,'0'),p,{tour,index:i,steps:count,stand:v.stand,
       yaw:Math.atan2(a-x,z-b)*180/Math.PI+(v.arc?interp(v.arc):0),fov:v.fov?interp(v.fov):70});
   }
 }
 if((mode==='lamp'||mode==='all')&&house==='sherman'){
  for(const action of ['out','lit'])add('lamps_'+action,poses.glass,{action});
 }
 return m;
}
module.exports={shots,extra,sample};
