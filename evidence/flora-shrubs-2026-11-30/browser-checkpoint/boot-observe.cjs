// Logging-only preload for the original payload command. No gate or browser option changes.
const fs = require('node:fs');
const { chromium } = require('/workspace/scratch/flora-tools/pw156/node_modules/playwright');
const launch = chromium.launch;
const clean = value => String(value).replace(/(https?:\/\/[^\s?]+)\?[^\s]+/g, '$1?[query omitted]').slice(0, 1500);
chromium.launch = async function (...args) {
  const browser = await launch.apply(this, args);
  const events = [];
  const newContext = browser.newContext;
  browser.newContext = async function (...contextArgs) {
    const context = await newContext.apply(this, contextArgs);
    context.on('page', page => {
      page.on('pageerror', e => events.push({ type: 'pageerror', text: clean(e.message) }));
      page.on('console', m => { if (m.type() === 'error') events.push({ type: 'console.error', text: clean(m.text()) }); });
      page.on('requestfailed', r => events.push({ type: 'requestfailed', url: clean(r.url()), error: r.failure()?.errorText }));
    });
    return context;
  };
  const close = browser.close;
  browser.close = async function (...closeArgs) {
    const states = [];
    for (const context of browser.contexts()) for (const page of context.pages()) {
      let timer;
      try {
        states.push(await Promise.race([
          page.evaluate(() => {
            const a = window.__chicago4d;
            return { url: location.pathname, ready: a?.ready, error: a?.error,
              problems: a?.problems?.slice(-20), device: a?.device,
              bootDetail: a?.bootDetail, lowMemory: a?.lowMemory,
              timings: typeof a?.boot?.timings === 'function' ? a.boot.timings() : null,
              phases: a?.boot?.phases, renderedAt: a?.boot?.renderedAt,
              readyAt: a?.boot?.readyAt };
          }),
          new Promise(resolve => { timer = setTimeout(() => resolve({ diagnostic: 'page evaluation unavailable within 5s' }), 5000); }),
        ]));
      } catch (e) { states.push({ diagnosticError: clean(e.message) }); }
      finally { clearTimeout(timer); }
    }
    fs.writeFileSync(process.env.FLORA_BOOT_DIAGNOSTIC_OUT, JSON.stringify({
      note: 'Observer only; original command, options, 90s readiness wait and verdict unchanged.',
      takenAt: new Date().toISOString(), states, events: events.slice(-200),
    }, null, 2) + '\n');
    return close.apply(this, closeArgs);
  };
  return browser;
};
