// Per frame: how many world draws program-warm held for an unread program (counters.unreadHeld delta),
// and runs of consecutive frames with held draws (how long a part of a person or carriage waited to appear).
const a = window.__chicago4d;
if (!window.__held) {
  const H = window.__held = { runs: [], cur: null, frames: 0 };
  let last = a.programWarm.counters.unreadHeld ?? 0, lastRead = a.programWarm.counters.readHeld ?? 0;
  const tick = () => {
    const c = a.programWarm.counters, u = c.unreadHeld ?? 0, r = c.readHeld ?? 0, t = performance.now();
    H.frames++;
    if (u > last) {
      if (!H.cur) H.cur = { at: +(t / 1000).toFixed(2), t0: t, frames: 0, held: 0, reads: 0 };
      H.cur.frames++; H.cur.held += u - last; H.cur.reads += r - lastRead; H.cur.ms = Math.round(t - H.cur.t0);
    } else if (H.cur) { H.cur.reads += r - lastRead; delete H.cur.t0; H.runs.push(H.cur); H.cur = null; }
    last = u; lastRead = r;
    requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}
return { installed: true };
