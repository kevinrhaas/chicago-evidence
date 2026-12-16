// SPDX-License-Identifier: GPL-3.0-or-later
import {fitGlove} from './glove.mjs';
import {bindRiderGrip} from './rider-grip.mjs';
import {bindSurface} from './surface.mjs';
const smooth=x=>{x=Math.min(1,Math.max(0,x));return x*x*(3-2*x)};
const sides=['l','r'];
export function simulate({THREE,geometry,body,coverGlovedHandsSteps,pose,root,tack,skinned,asset,yt,side,gait,riding,config,saddleTargets,tubeThrough}){
 const {Vector3:V,Quaternion:Q}=THREE;
 const f=riding.fitFor(config.fit,asset,side?'side':'astride');
 const arm=bindRiderGrip(THREE,pose,root,tack,tubeThrough);
 const hands=Object.fromEntries(sides.map(s=>[s,pose.bones['hand_'+s]]));
 const pos=b=>b.getWorldPosition(new V()),rot=b=>b.getWorldQuaternion(new Q());
 const surfaces=skinned.filter(m=>m.material.name==='skin'||/glove/.test(m.material.name));
 for(const m of surfaces){const r=!process.env.NO_FIT&&fitGlove(m,THREE);if(r)console.error(JSON.stringify(r));}
 if(surfaces.some(m=>/glove/.test(m.material.name))){
    const clone=body.clone(false);
    for(const m of surfaces){
      const copy=m.clone();copy.geometry=m.geometry.clone();clone.add(copy);
    }
    for(const unused of coverGlovedHandsSteps(clone)){}
    const proof=clone.userData.chicagoHands;
    if(proof.closed.length!==2||proof.culled.length!==1)throw Error('Glove coverage proof failed');
    console.error(JSON.stringify(proof));
 }
 const reins=tack.parts.free.children.filter(m=>m.name==='tack:rein');
 const checks=sides.map(s=>surfaces.map(m=>bindSurface(m,s,THREE,geometry)).filter(Boolean));
 const previous={};
 const life={next:Infinity,look:0,want:0,nod:0,wantNod:0};
 const dt=1/60;
 for(let frame=0;frame<=120;frame++){
  const u=Math.min(frame,120-frame);
  const reach=smooth(u/20), close=smooth((u-20)/18), carry=smooth((u-38)/16);
  const pace=config.ride.walk_m_s * carry;
  gait.advance(pace*dt,pace,dt);
  root.updateMatrixWorld(true);
  const L=riding.riderLife(life,{level:gait.level,moving:gait.moving,phase:gait.phase,dt,now:frame*dt,rand:()=>0.5});
  const lean=riding.leanAt(f,gait.level)+L.lean;
  const t=saddleTargets(tack,f,{lean,rise:L.rise,give:L.give}),w=t.world(root);
  const spec={...w,look:L.look,sway:L.sway,nod:L.nod,...riding.bodyPose(f)};
  pose.apply(spec);
  // Set the strap on the nominal seat-relative hand supports first.
  // The open hand withdraws independently along the back of the palm.
  tack.update(t.rootFrame(root,pose));
  arm.route();
  const target={};
  for(const s of sides)target[s]=w.hands[s].clone().add(new V(0,0,.065*(1-reach)+.003*(1-close)).applyQuaternion(rot(hands[s])));
  const short=pose.apply({...spec,hands:target});
  arm.pose(close);
  root.updateMatrixWorld(true);
  for(const [i,s] of sides.entries()){
   const wrist=pos(hands[s]), q=rot(hands[s]), prior=previous[s];
   const point=n=>pos(pose.bones[n+'_'+s]);
   const bend=point('middle_01').sub(wrist).angleTo(point('middle_03').sub(point('middle_02')))*180/Math.PI;
   const inward=new V(0,0,-1).applyQuaternion(q).dot(pos(hands[s==='l'?'r':'l']).sub(wrist).normalize());
   const row={asset,inward,yt,lod:config.rider.lod,s,frame,close,reach,pace,bend,
     step:prior?wrist.distanceTo(prior.wrist)*1000:0,turn:prior?q.angleTo(prior.q)*180/Math.PI:0,
     wristError:wrist.distanceTo(target[s])*1000,short:short['arm_'+s]*1000};
   if(!checks[i].length)throw Error('No hand surfaces '+asset);
   if(process.env.WRISTS)console.log(JSON.stringify(row));
   else if(!process.env.SKIP || frame % Number(process.env.SKIP)===0){
     for(const check of checks[i])console.log(JSON.stringify({...row,...check(reins[i])}));
   }
   previous[s]={wrist,q};
  }
 }
 arm.release();
}
