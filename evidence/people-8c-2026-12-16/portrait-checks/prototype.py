from pathlib import Path
import difflib
dest=Path(__file__).resolve().parent.parent/'H17'
changes=[]
def compare(name,old,new):
    file='chicago/4d/renderers/web/js/'+name
    changes.append(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='a/'+file,tofile='b/'+file)))
name='human-hair-dynamics.js'
old=Path('renderers/web/js/'+name).read_text()
s=old.replace('addedTriangles = 0, setVisible, tied', 'addedTriangles = 0, setVisible, setDensity, tied')
s=s.replace('    this.tied = tied;', '''    this.setDensity = setDensity;
    this.density = 0;
    this.wanted = this.held = this.parked = false;
    this.tied = tied;''')
s=s.replace('  enable(on) {','  enable(on, density = on ? 1 : 0, parked = false) {')
s=s.replace('''    this.enabled = on;
    if (!on) { this.spring.reset(); this.initialized = false; }''','''    this.enabled = on;
    if (density !== this.density) this.setDensity?.(density);
    this.density = density;
    this.parked = parked;
    if (!on) {
      if (!parked) this.spring.reset();
      this.initialized = false;
    }''')
s=s.replace('    } else { this.velocityX = this.velocityZ = 0; this.spring.reset(); }','''    } else {
      this.velocityX = this.velocityZ = 0;
      // Re-entry after budget pressure has no valid velocity sample. Keep
      // the decaying tip pose, but discard motion after a teleport or stall.
      if (this.initialized || dt >= .2) this.spring.reset();
    }''')
s=s.replace('this.setVisible = null; this.uniform = null;', 'this.setVisible = this.setDensity = null; this.uniform = null;')
a=s.index('    let heads = 0, triangles = 0');b=s.index('    Object.assign(this.stats',a)
s=s[:a]+'''    // Reserve outgoing draws until their card density reaches zero. A new
    // layer waits for real room under both limits. Tier switches stay strict.
    const changingTier = detail !== this.stats.detail;
    const step = clamp(finite(dt) * 7.5, 0, 1);
    let wanted = 0, cost = 0, heads = 0, triangles = 0, addedTriangles = 0;
    for (const a of list) {
      const h = a.hair.runtime;
      h.wanted = wanted < q.heads && cost + h.triangles <= q.triangles;
      if (h.wanted) { wanted++; cost += h.triangles; }
      h.held = !changingTier && h.density > (h.wanted ? 0 : step)
        && heads < q.heads && triangles + h.triangles <= q.triangles;
      if (h.held) { heads++; triangles += h.triangles; addedTriangles += h.addedTriangles; }
    }
    for (const a of list) {
      const h = a.hair.runtime;
      if (!h.held) {
        if (!h.wanted || heads >= q.heads || triangles + h.triangles > q.triangles) {
          h.enable(false, 0, true);
          h.spring.advance(dt, 0, 0);
          continue;
        }
        heads++; triangles += h.triangles; addedTriangles += h.addedTriangles;
      }
      const density = changingTier || (!h.held && !h.parked) ? 1
        : clamp(h.density + (h.wanted ? step : -step), 0, 1);
      h.enable(true, density);
      h.advance(dt, a, q);
    }
'''+s[b:]
compare(name,old,s)
name='human-hair.js';old=Path('renderers/web/js/'+name).read_text()
s=old.replace('strands per card, opacity, hat band','strands per card, density, hat band')
s=s.replace('    diffuseColor.a *= cov * chiCards.y;', '''    // Each card has a stable random seed. Stagger the cutoff across cards
    // even without multisampling instead of fading every ribbon at once.
    if (chiCards.y < 1.0) cov *= smoothstep(0.0, 0.1, chiCards.y - 0.9 * vChiCard.z);
    diffuseColor.a *= cov;''')
s=s.replace('    setVisible: on => { if (mesh)', '''    setDensity: amount => {
      material.userData.chiCards.value.y = amount;
      if (faceMaterial) faceMaterial.userData.chiCards.value.y = amount;
    },
    setVisible: on => { if (mesh)''')
compare(name,old,s)
(dest/'prototype.patch').write_text(''.join(changes))
