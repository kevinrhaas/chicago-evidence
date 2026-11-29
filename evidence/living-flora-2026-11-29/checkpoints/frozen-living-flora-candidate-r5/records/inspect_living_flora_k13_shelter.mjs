// Read-only inspection of one actual compressed K13 asset and production hooks.
// No browser, WebGL context, app source mutation, test gate or performance claim.
import fs from 'node:fs';
import crypto from 'node:crypto';
import { register } from 'node:module';
const root = '/workspace/work/living-flora/chicago/4d/';
const vendor = new URL(`file://${root}renderers/web/vendor/three-0.185.1/`);
register(`data:text/javascript,${encodeURIComponent(`export function resolve(s,c,next) {
  if (s === 'three') return {url:${JSON.stringify(new URL('three.module.js',vendor).href)},shortCircuit:true};
  return next(s,c);
}`)}`, import.meta.url);
const THREE = await import('three');
const { MeshoptDecoder } = await import(new URL('addons/libs/meshopt_decoder.module.js',vendor));
const { isWallVineMaterial } = await import(`file://${root}renderers/web/js/leaf-light.js`);
const { patchSeason, applySeasonLook, seasonUniforms } = await import(`file://${root}renderers/web/js/season.js`);
const asset = `${root}assets/web/pullman_glasshouse_1800_calumet_pavilion__as_standing_1904.glb`;
const bytes = fs.readFileSync(asset);
const jsonLength = bytes.readUInt32LE(12);
const doc = JSON.parse(bytes.subarray(20,20+jsonLength));
const bin = bytes.subarray(20+jsonLength+8);
const mi = doc.materials.findIndex(m => m.name === 'k13_foliage');
const pr = doc.meshes.flatMap(m=>m.primitives).find(p=>p.material === mi);
const accessor = doc.accessors[pr.attributes.NORMAL];
const view = doc.bufferViews[accessor.bufferView];
const encoded = view.extensions.EXT_meshopt_compression;
await MeshoptDecoder.ready;
const decoded = new Uint8Array(encoded.count*encoded.byteStride);
MeshoptDecoder.decodeGltfBuffer(decoded,encoded.count,encoded.byteStride,
  bin.subarray(encoded.byteOffset,encoded.byteOffset+encoded.byteLength),encoded.mode,encoded.filter);
if (accessor.componentType !== 5120 || !accessor.normalized) throw Error('Unexpected normal format');
const normals = new Int8Array(decoded.buffer);
let upward = 0, firstUp = null;
for(let i=0;i<accessor.count;i++) {
  const ny = Math.max(-1,normals[(accessor.byteOffset??0)+i*encoded.byteStride+1]/127);
  if(ny > .8) {upward++;if(firstUp === null)firstUp={vertex:i,normalY:ny};}
}
if(!upward) throw Error('No upward production foliage normals');
const definition = doc.materials[mi];
const material = new THREE.MeshStandardMaterial({roughness:definition.pbrMetallicRoughness.roughnessFactor});
material.color.fromArray(definition.pbrMetallicRoughness.baseColorFactor);
const wallVine = isWallVineMaterial(material);
material.name = 'merged'; // buildings.js's actual name assigned to every batch.
const shader = {uniforms:{},vertexShader:THREE.ShaderLib.standard.vertexShader,fragmentShader:THREE.ShaderLib.standard.fragmentShader};
patchSeason(material);
material.onBeforeCompile(shader,{});
applySeasonLook('winter','1904-02-15');
const result = {
  kind:'read-only asset decode and production shader-hook assembly',
  asset,asset_sha256:crypto.createHash('sha256').update(bytes).digest('hex'),
  material_index:mi,original_material:definition,
  decoded_published_normals:accessor.count,upward_over_0_8:upward,first_up:firstUp,
  wall_vine_exemption:wallVine,batch_material_name:material.name,
  patch_installed:shader.fragmentShader.includes('diffuseColor.rgb = chiSeason('),
  kind_uniform:shader.uniforms.uChiSeasonKind?.value,
  snow_uniform:shader.uniforms.uChiSnow?.value,
  shared_snow_uniform:shader.uniforms.uChiSnow === seasonUniforms.uChiSnow,
  shader_shelter_or_roof_mask:/shelter|roofMask|underRoof/i.test(shader.vertexShader+shader.fragmentShader),
  upward_snow_cover_bound:[.7,1],
  interpretation:'The actual opaque interior foliage receives the exterior winter albedo wrapper. For kind=1, world-normal-up=1 and winter snow=1, its cover term is 0.7..1 before lighting, independent of sun shadow. No shelter/roof exemption is present.',
  browser_or_gpu_render_performed:false,actual_camera_visibility_certified:false,performance_claim:false,
  app_or_index_modified:false,time_utc:new Date().toISOString(),
};
if(wallVine || !result.patch_installed || result.kind_uniform!==1 || result.snow_uniform!==1 || !result.shared_snow_uniform) throw Error('Expected production path was not assembled');
process.stdout.write(JSON.stringify(result,null,2)+'\n');
