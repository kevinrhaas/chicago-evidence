// SPDX-License-Identifier: GPL-3.0-or-later
// Mounted rider only. Blend from the bind pose, without moving any joint root or wrist.
export function bindRiderGrip(THREE, pose, root, tack, tubeThrough) {
  const { Vector3: V, Quaternion: Q } = THREE;
  const active = [];
  const routes = [];
  const reins = tack.parts.free.children.filter(m => m.name === 'tack:rein');
  if (reins.length !== 2) throw Error('Expected an individual rein on each side');
  for (const [i, side] of ['l','r'].entries()) {
    const sign = i ? -1 : 1;
    const bone = n => pose.bones[n + '_' + side];
    const hand = bone('hand');
    const len = bone('middle_01').position.y;
    const target = (node, end, open=node.quaternion) => active.push({ node, start: node.quaternion.clone(), open:open.clone(), end });
    for (const [f, weight] of [['index',0.93],['middle',1],['ring',1.04],['pinky',1.08]]) {
      for (const [j, angle] of [48,48,25].entries()) {
        const b = bone(f + '_0' + (j + 1));
        const end = b.quaternion.clone().multiply(new Q().setFromAxisAngle(new V(1,0,0), -angle * weight * Math.PI / 180));
        // Give the little finger room to fold beside the ring finger.
        // Its knuckle stays where the artist placed it.
        if (f === 'pinky' && j === 0) end.premultiply(new Q().setFromAxisAngle(new V(0,0,1), sign * 5 * Math.PI / 180));
        target(b,end,f==='pinky' && j===0 ? b.quaternion.clone().premultiply(new Q().setFromAxisAngle(new V(0,0,1), sign*5*Math.PI/180)) : b.quaternion);
      }
    }
    // Local Y follows each digit. Aim the thumb against the curled
    // fingers while leaving the web open. Local -Z points into the palm.
    const parent = new Q();
    for (const [j, [x,y,z]] of [[0.9,0.06,-0.46],[-0.26,0.74,-0.78],[-0.80,0.23,-0.49]].entries()) {
      const b = bone('thumb_0' + (j+1));
      const dir = new V(x * sign, y, z).normalize().applyQuaternion(parent.clone().invert());
      const q = new Q().setFromUnitVectors(new V(0,1,0).applyQuaternion(b.quaternion), dir).multiply(b.quaternion);
      target(b,q);
      parent.multiply(q);
    }
    // The original line ends at middle_01 inside the hand. Round its last
    // few sections around the little-finger side, then across the palm.
    const guide = [[-0.78,1.60,-0.34],[-0.74,0.68,-0.38],[-0.42,0.69,-0.40],[0.16,0.89,-0.29]]
      .map(([x,y,z]) => new V(sign*x*len, y*len, z*len));
    const geometry = reins[i].geometry;
    routes.push({ geometry, hand, guide, line: [] });
  }
  return {
    // Call once, immediately after the riding system updates the tack.
    pose(weight) {
      for (const {node,open,end} of active) node.quaternion.copy(open).slerp(end, node.name.startsWith('thumb_01') ? 1-(1-weight)**2 : weight);
    },
    route() {
      for (const {geometry,hand,guide,line} of routes) {
        hand.updateWorldMatrix(true,true);

        const pos = geometry.attributes.position;
        const corner = new V();
        // Prototype reads the original 4-sided line to avoid changing
        // saddlery.js. In production guide the points before tubeThrough.
        for (let j = 0; j < pos.count/4; j++) {
          const c = (line[j] ??= new V()).set(0,0,0);
          for(let k=0;k<4;k++) c.add(corner.fromBufferAttribute(pos,j*4+k));
          c.multiplyScalar(.25);
          const g = guide[j - pos.count / 4 + guide.length];
          if (g) c.copy(root.worldToLocal(hand.localToWorld(corner.copy(g))));
        }
        tubeThrough(line, .0055, geometry, 4);
      }
    },
    release() {
      for (const {node,start} of active) node.quaternion.copy(start);
      for (const {hand} of routes) hand.updateWorldMatrix(true,true);
    }
  };
}
