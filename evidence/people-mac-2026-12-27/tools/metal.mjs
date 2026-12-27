// Preload: run a repo browser check headed on this Mac's GPU instead of SwiftShader; repo tool unedited.
import { createRequire } from 'node:module';
const { chromium } = createRequire('<repo>/chicago/4d/tools/x.mjs')('playwright');
const launch = chromium.launch.bind(chromium);
chromium.launch = async (o = {}) => {
  const args = (o.args ?? []).filter((a) => !/swiftshader|--use-gl=|--use-angle=|--no-sandbox/.test(a));
  const b = await launch({ ...o, executablePath: undefined, headless: false, args: [...args, '--ignore-gpu-blocklist', '--use-angle=metal'] });
  const p = await b.newPage();
  const gpu = await p.evaluate(() => { const g = document.createElement('canvas').getContext('webgl2'); const d = g.getExtension('WEBGL_debug_renderer_info'); return g.getParameter(d.UNMASKED_RENDERER_WEBGL); });
  await p.close();
  console.log(`[metal-shim] Chromium ${b.version()} | ${gpu}`);
  if (/swiftshader|software|llvmpipe/i.test(gpu)) throw new Error('software renderer: ' + gpu);
  return b;
};
