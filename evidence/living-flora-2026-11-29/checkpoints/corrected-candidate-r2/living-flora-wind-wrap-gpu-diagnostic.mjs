// Supporting diagnostic only: execute the actual production vertex deformation
// through WebGL2 transform feedback. No renderer gate or frame ceiling changed.
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url), { chromium } = require('playwright');
const root = '/workspace/work/living-flora-wind/chicago/4d/renderers/web';
const out = process.env.QA_OUT || '/workspace/work/living-flora-wind-gpu-result.json';
const server = http.createServer((req, res) => {
  if (req.url === '/') {
    res.setHeader('Content-Type', 'text/html');
    res.end('<link rel="icon" href="data:,"><script type="importmap">{"imports":{"three":"/vendor/three-0.185.1/three.module.js","three/addons/":"/vendor/three-0.185.1/addons/"}}</script>');
    return;
  }
  let file = path.join(root, decodeURI(req.url.split('?')[0]));
  if (req.url === '/js/tree-surface.js' && process.env.QA_OLD_TREE) file = process.env.QA_OLD_TREE;
  if (req.url === '/js/garden-wind.js' && process.env.QA_OLD_GARDEN) file = process.env.QA_OLD_GARDEN;
  if (!fs.existsSync(file)) { res.writeHead(404); res.end('missing'); return; }
  res.setHeader('Content-Type', file.endsWith('.js') ? 'text/javascript' : 'application/octet-stream');
  fs.createReadStream(file).pipe(res);
});
await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
const browser = await chromium.launch({ executablePath: process.env.PW_EXECUTABLE,
  args: ['--no-sandbox', '--enable-unsafe-swiftshader'] });
try {
  const page = await browser.newPage();
  const pageErrors = [];
  page.on('pageerror', e => pageErrors.push(String(e)));
  await page.goto(`http://127.0.0.1:${server.address().port}/`);
  const result = await page.evaluate(async () => {
    const THREE = await import('three');
    const { patchTreeWind } = await import('/js/tree-surface.js');
    const { patchGardenWind, packGardenWind } = await import('/js/garden-wind.js');
    const { WIND_SCENE } = await import('/js/wind-gust.js');
    const gl = document.createElement('canvas').getContext('webgl2');
    if (!gl) throw Error('WebGL2 unavailable');
    const checks = [], rows = [];
    const check = (yes, what) => { if (!yes) throw Error(what); checks.push(what); };
    const direction = new THREE.Vector3(...WIND_SCENE);
    const makeProgram = (kind, pass, leaf = false) => {
      const mat = new ({ colour: THREE.MeshStandardMaterial, depth: THREE.MeshDepthMaterial,
        distance: THREE.MeshDistanceMaterial }[pass])();
      if (kind === 'tree') patchTreeWind(mat, { value: 11.4 }, { leaves: leaf ? { value: 1 } : false });
      else patchGardenWind(mat, { leaves: leaf, flutter: { value: 1 } });
      const shader = { uniforms: {}, fragmentShader: '', vertexShader: `
#define USE_BATCHING
in vec3 position;
uniform mat4 modelMatrix;
uniform mat4 testMatrix;
out vec3 windPosition;
void main() {
  mat4 batchingMatrix = testMatrix;
  #include <begin_vertex>
  windPosition = (modelMatrix * batchingMatrix * vec4(transformed, 1.0)).xyz;
  gl_Position = vec4(0.0, 0.0, 0.0, 1.0);
}` };
      mat.onBeforeCompile(shader);
      const vertex = '#version 300 es\nprecision highp float;\n'
        + shader.vertexShader.replace(/attribute /g, 'in ')
          .replace('#include <begin_vertex>', THREE.ShaderChunk.begin_vertex);
      const compile = (type, text) => {
        const sh = gl.createShader(type); gl.shaderSource(sh, text); gl.compileShader(sh);
        if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(sh) + '\n' + text);
        return sh;
      };
      const vs = compile(gl.VERTEX_SHADER, vertex);
      const fs = compile(gl.FRAGMENT_SHADER, '#version 300 es\nprecision highp float;\nout vec4 c;void main(){c=vec4(1.0);}');
      const program = gl.createProgram(); gl.attachShader(program, vs); gl.attachShader(program, fs);
      gl.transformFeedbackVaryings(program, ['windPosition'], gl.INTERLEAVED_ATTRIBS); gl.linkProgram(program);
      if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(program));
      gl.deleteShader(vs); gl.deleteShader(fs); mat.dispose();
      return program;
    };
    const read = (program, matrix, position, flex, t = 11.4, flutter = 1, model = new THREE.Matrix4()) => {
      gl.useProgram(program);
      const vao = gl.createVertexArray(); gl.bindVertexArray(vao);
      const p = gl.getAttribLocation(program, 'position'); gl.vertexAttrib3f(p, ...position);
      const a = gl.getAttribLocation(program, 'aFlex'); if (a >= 0) gl.vertexAttrib1f(a, flex);
      const g = gl.getAttribLocation(program, 'aGardenWind'); if (g >= 0) gl.vertexAttrib1f(g, flex);
      gl.uniformMatrix4fv(gl.getUniformLocation(program, 'modelMatrix'), false, model.elements);
      gl.uniformMatrix4fv(gl.getUniformLocation(program, 'testMatrix'), false, matrix.elements);
      gl.uniform1f(gl.getUniformLocation(program, 'uWind'), t);
      gl.uniform1f(gl.getUniformLocation(program, 'uGustClock'), t);
      gl.uniform1f(gl.getUniformLocation(program, 'uChiLeafFlutter'), flutter);
      gl.uniform1f(gl.getUniformLocation(program, 'uGardenFlutter'), flutter);
      const buffer = gl.createBuffer(); gl.bindBuffer(gl.TRANSFORM_FEEDBACK_BUFFER, buffer);
      gl.bufferData(gl.TRANSFORM_FEEDBACK_BUFFER, 12, gl.STREAM_READ);
      const feedback = gl.createTransformFeedback(); gl.bindTransformFeedback(gl.TRANSFORM_FEEDBACK, feedback);
      gl.bindBufferBase(gl.TRANSFORM_FEEDBACK_BUFFER, 0, buffer);
      gl.enable(gl.RASTERIZER_DISCARD); gl.beginTransformFeedback(gl.POINTS);
      gl.drawArrays(gl.POINTS, 0, 1); gl.endTransformFeedback(); gl.disable(gl.RASTERIZER_DISCARD);
      const data = new Float32Array(3); gl.getBufferSubData(gl.TRANSFORM_FEEDBACK_BUFFER, 0, data);
      gl.bindBufferBase(gl.TRANSFORM_FEEDBACK_BUFFER, 0, null);
      gl.bindTransformFeedback(gl.TRANSFORM_FEEDBACK, null); gl.deleteTransformFeedback(feedback);
      gl.deleteBuffer(buffer); gl.bindVertexArray(null); gl.deleteVertexArray(vao);
      if (gl.getError() !== gl.NO_ERROR) throw Error('WebGL error after feedback');
      return new THREE.Vector3(...data);
    };
    const programmes = {};
    for (const kind of ['tree', 'crop']) for (const pass of ['colour', 'depth', 'distance']) {
      programmes[`${kind}-${pass}`] = makeProgram(kind, pass);
      programmes[`${kind}-${pass}-leaf`] = makeProgram(kind, pass, true);
    }
    const Y = new THREE.Vector3(0, 1, 0), matrix = new THREE.Matrix4(), origin = new THREE.Vector3(100, 0, -200);
    for (const scale of [[1, 1, 1], [0.5, 0.8, 1.7], [1.8, 1.4, 0.6]]) {
      let reference = null;
      for (const yaw of [0, Math.PI / 2, Math.PI, Math.PI * 1.5, 0.73]) {
        matrix.compose(origin, new THREE.Quaternion().setFromAxisAngle(Y, yaw), new THREE.Vector3(...scale));
        for (const kind of ['tree', 'crop']) {
          const pos = kind === 'tree' ? [0, 10, 0] : [0, 2, 0], weight = kind === 'tree' ? 0.75 : 1;
          const base = new THREE.Vector3(...pos).applyMatrix4(matrix);
          const values = ['colour', 'depth', 'distance'].map(pass => read(programmes[`${kind}-${pass}`], matrix, pos, weight));
          check(values[0].distanceTo(values[1]) === 0 && values[0].distanceTo(values[2]) === 0,
            `${kind} colour/depth/distance identical yaw${yaw.toFixed(2)} scale${scale}`);
          const delta = values[0].clone().sub(base);
          check(Math.abs(delta.y) < 0.00003 && Math.abs(delta.x * direction.z - delta.z * direction.x) < 0.00003,
            `${kind} keeps compass direction yaw${yaw.toFixed(2)} scale${scale}`);
          check(delta.length() > 0.0001, `${kind} actually moves`);
          const root = read(programmes[`${kind}-colour`], matrix, [0, 0, 0], 0);
          check(root.distanceTo(origin) < 0.00003, `${kind} root fixed yaw${yaw.toFixed(2)} scale${scale}`);
          if (kind === 'tree') {
            if (reference) check(delta.distanceTo(reference) < 0.00004, `tree yaw does not turn or resize the wind ${yaw.toFixed(2)}`);
            else reference = delta;
          }
          rows.push({ kind, yaw, scale, delta: delta.toArray() });
        }
        const wall = read(programmes['tree-colour-leaf'], matrix, [0.1, 2, 0], -0.5);
        const wallBase = new THREE.Vector3(0.1, 2, 0).applyMatrix4(matrix);
        const wallDelta = wall.sub(wallBase).applyMatrix3(new THREE.Matrix3().setFromMatrix4(matrix).invert());
        check(wallDelta.x >= -0.00004, `wall ivy only lifts outward yaw${yaw.toFixed(2)}`);
      }
    }
    matrix.identity();
    const fixed = read(programmes['crop-colour'], matrix, [0.2, 2.5, 0.4], 0);
    check(fixed.distanceTo(new THREE.Vector3(0.2, 2.5, 0.4)) < 0.000001, 'poles, soil and heavy fruit fixed');
    const leaf = packGardenWind(false, 1);
    const full = read(programmes['crop-colour-leaf'], matrix, [0, 1, 0], leaf, 11.4, 1);
    const light = read(programmes['crop-colour-leaf'], matrix, [0, 1, 0], leaf, 11.4, 0);
    check(full.distanceTo(light) > 0.0001, 'Full leaf tip flutters');
    check(light.distanceTo(new THREE.Vector3(0, 1, 0)) < 0.000001, 'Light omits fine flutter');
    for (const pass of ['depth', 'distance']) {
      check(read(programmes[`crop-${pass}-leaf`], matrix, [0, 1, 0], leaf).distanceTo(full) === 0,
        `${pass} leaf flutter matches colour exactly`);
    }
    check(read(programmes['crop-colour-leaf'], matrix, [0, 0, 0], packGardenWind(true, 0)).length() === 0,
      'leaf petiole at soil stays fixed');
    // Exercise the real GPU deformation across the shared clock seam, with
    // nonzero root phase, yaw and nonuniform scale. Both dormant canes and
    // fluttering leaves must remain continuous in every shadow pass.
    matrix.compose(origin, new THREE.Quaternion().setFromAxisAngle(Y, 0.73), new THREE.Vector3(0.7, 0.9, 1.5));
    for (const leaf of [false, true]) {
      const suffix = leaf ? '-leaf' : '', weight = leaf ? packGardenWind(true, 1) : 1;
      for (const pass of ['colour', 'depth', 'distance']) {
        const program = programmes[`crop-${pass}${suffix}`];
        const before = read(program, matrix, [0.2, 2, 0.4], weight, 239.999);
        const at = read(program, matrix, [0.2, 2, 0.4], weight, 0);
        const after = read(program, matrix, [0.2, 2, 0.4], weight, 0.001);
        check(before.distanceTo(at) < 0.0002 && after.distanceTo(at) < 0.0002,
          `crop ${leaf ? 'leaf' : 'cane'} ${pass} stays continuous at 240s wrap`);
        rows.push({ seam: true, leaf, pass, before: before.toArray(), at: at.toArray(), after: after.toArray() });
      }
    }
    for (const program of Object.values(programmes)) gl.deleteProgram(program);
    return { passed: checks.length, checks, rows, source: 'actual tree-surface.js / garden-wind.js production shader hooks',
      renderer: gl.getParameter(gl.RENDERER), version: gl.getParameter(gl.VERSION),
      performanceClaim: false };
  });
  if (pageErrors.length) throw Error(pageErrors.join('\n'));
  fs.writeFileSync(out, JSON.stringify(result, null, 2) + '\n');
  console.log(JSON.stringify({ passed: result.passed, output: out, renderer: result.renderer }));
} finally { await browser.close(); server.close(); }
