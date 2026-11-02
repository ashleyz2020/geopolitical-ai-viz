// Builds the chip page's 3D model from the AMD Ryzen render files and writes it two ways:
//   chip/chip_amd.glb        the optimized model (for a web server, or to open in a 3D viewer)
//   chip/chip_amd_model.js   the same bytes as base64 in window.CHIP_GLB_B64, so index.html works from file://
//
// Source: "AMD Ryzen 7 8745HS Processor 3D Tech Render" (royalty-free license), files in ../chip_assets/amd/:
//   AMD.fbx (the scene), and two of its textures: tex/Tech 002.png (die circuitry) and tex/查看图片.png (circuit map).
// What this does:
//   - keeps only the chip (drops the background "circuit city", ground planes, lights, camera and light rods)
//   - turns it so the render's camera side faces +z, scales it to about 3.5 units wide and centers it
//   - names each part by its job (frame, lid, logo, die, ...) so chip/chip.js can give it a material
//   - gives the die, floor, lid and light walls flat top-down texture coordinates
//   - crops and shrinks the two textures (8192 px -> 512 and 1024 px, WebP), merges the 100 edge lights into one mesh,
//     and compresses the mesh data with meshopt
// The materials in the file are placeholders; chip.js sets the real ones.
//
// Run:  cd scripts/chip && npm install && npm run amd
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

globalThis.self = globalThis; globalThis.window = globalThis;   // FBXLoader expects a browser-like global
globalThis.document = { createElementNS: () => ({ style: {} }), createElement: () => ({ style: {} }) };
const THREE = await import('three');
const { FBXLoader } = await import('three/examples/jsm/loaders/FBXLoader.js');
const { mergeGeometries } = await import('three/examples/jsm/utils/BufferGeometryUtils.js');
const { Document, NodeIO } = await import('@gltf-transform/core');
const { ALL_EXTENSIONS } = await import('@gltf-transform/extensions');
const { weld, meshopt, prune } = await import('@gltf-transform/functions');
const { MeshoptEncoder, MeshoptDecoder } = await import('meshoptimizer');
const sharp = (await import('sharp')).default;

const here = path.dirname(fileURLToPath(import.meta.url));
const repo = process.env.REPO || path.resolve(here, '..', '..');
const src = process.env.AMD_SRC || path.resolve(repo, '..', 'chip_assets', 'amd');
const texDir = path.join(src, 'AMD Ryzen 7 8745HS Processor 3D Tech Render', 'tex');
const outDir = path.join(repo, 'chip');

// ---------------------------------------------------------------- read the FBX, keep the chip
const buf = fs.readFileSync(path.join(src, 'AMD.fbx'));
const root = new FBXLoader().parse(buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength), '');
root.updateMatrixWorld(true);

// FBX object name (Cinema 4D, partly Chinese) -> part name used by chip.js
const ROLE = {
  'Boole/立方体_2_2_2': 'frame',            // white top plate with the window cut out
  'Boole/挤压_3': 'frame_wall',             // the window's inner walls
  '挤压/挤压_2': 'lid',                     // raised metal lid
  '挤压_1/挤压_1_2': 'logo',                // "AMD RYZEN 7 8745HS" lettering on the lid
  'AMD/Plane_5': 'die',                     // die (glowing circuitry)
  'AMD_2/Plane_9': 'floor',                 // floor of the window around the die
  'AMD_2/立方体_2': 'layer_top',            // layered edge, top to bottom
  'AMD_2/扫描_1': 'strip_top',              // glowing strip
  'AMD_2/立方体_1': 'layer_mid',
  'AMD_2/扫描': 'strip_low',                // glowing strip
  'AMD_2/立方体_2_3_2': 'layer_base',
  'AMD/Plane_3': 'wall', 'AMD/Plane_6': 'wall', 'AMD/Plane_7': 'wall', 'AMD/Plane_8': 'wall',   // light walls under the lid
};
const S = 1 / 18;   // scene units -> page units (package ends up 3.53 x 2.14)
const fix = new THREE.Matrix4().makeScale(S, S, S).multiply(new THREE.Matrix4().makeRotationY(-Math.PI / 2));
const groups = {};
for (const g of root.children.filter((c) => c.name === 'AMD' || c.name === 'AMD_2')) g.traverse((o) => {
  if (!o.isMesh) return;
  const role = o.parent.name === '克隆' ? 'edge_lights' : ROLE[o.parent.name + '/' + o.name];
  if (!role) return;                                   // light rods and the helper plane are left out
  const geo = o.geometry.clone().applyMatrix4(o.matrixWorld).applyMatrix4(fix);
  for (const k of Object.keys(geo.attributes)) if (!['position', 'normal', 'uv'].includes(k)) geo.deleteAttribute(k);
  if (!geo.attributes.uv) geo.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(geo.attributes.position.count * 2), 2));
  geo.clearGroups();
  (groups[role] = groups[role] || []).push(geo);
});
const parts = Object.entries(groups).map(([name, list]) => ({ name, geo: list.length > 1 ? mergeGeometries(list) : list[0] }));
const box = new THREE.Box3(); parts.forEach((p) => { p.geo.computeBoundingBox(); box.union(p.geo.boundingBox); });
const c = box.getCenter(new THREE.Vector3());
for (const p of parts) {
  p.geo.translate(-c.x, 0, -c.z);
  p.geo.computeBoundingBox();
  const bb = p.geo.boundingBox, P = p.geo.attributes.position, U = p.geo.attributes.uv;
  // flat texture coordinates seen from above (u along x, v along z) for the parts that carry a texture
  if (['die', 'floor', 'lid', 'logo'].includes(p.name)) {
    const ref = p.name === 'logo' ? parts.find((q) => q.name === 'lid').geo.boundingBox : bb;
    for (let i = 0; i < P.count; i++) U.setXY(i, (P.getX(i) - ref.min.x) / (ref.max.x - ref.min.x), 1 - (P.getZ(i) - ref.min.z) / (ref.max.z - ref.min.z));
  }
  // light walls: v = height above the floor (0 at the bottom, 1 at the top)
  if (p.name === 'wall') for (let i = 0; i < P.count; i++) U.setXY(i, 0, (P.getY(i) - bb.min.y) / (bb.max.y - bb.min.y));
  // the lettering lies exactly on the lid's top face; lift it a hair so the two never flicker
  if (p.name === 'logo') p.geo.translate(0, 0.004, 0);
  console.log(p.name.padEnd(12), String(P.count).padStart(5), 'verts',
    'x', bb.min.x.toFixed(3), bb.max.x.toFixed(3), 'y', bb.min.y.toFixed(3), bb.max.y.toFixed(3), 'z', bb.min.z.toFixed(3), bb.max.z.toFixed(3));
}

// ---------------------------------------------------------------- textures
// die: the center of "Tech 002" as a gray brightness mask (chip.js tints it); floor: part of the circuit map
const dieTex = await sharp(path.join(texDir, 'Tech 002.png'), { limitInputPixels: false })
  .extract({ left: 3072, top: 3072, width: 2048, height: 2048 }).resize(512, 512).grayscale().normalise()
  .linear(1.35, -18).webp({ quality: 82 }).toBuffer();
const floorTex = await sharp(path.join(texDir, '查看图片.png'), { limitInputPixels: false })
  .extract({ left: 2048, top: 2900, width: 4096, height: 2382 }).resize(1024, 596).grayscale().webp({ quality: 80 }).toBuffer();

// ---------------------------------------------------------------- write the glTF
await MeshoptEncoder.ready; await MeshoptDecoder.ready;
const doc = new Document(); const b = doc.createBuffer(); const scene = doc.createScene('chip');
doc.createExtension(ALL_EXTENSIONS.find((E) => E.EXTENSION_NAME === 'EXT_texture_webp')).setRequired(true);
const tex = (name, data) => doc.createTexture(name).setImage(new Uint8Array(data)).setMimeType('image/webp');
const T_DIE = tex('die', dieTex), T_FLOOR = tex('floor', floorTex);
for (const p of parts) {
  const g = p.geo, prim = doc.createPrimitive();
  prim.setAttribute('POSITION', doc.createAccessor().setType('VEC3').setArray(new Float32Array(g.attributes.position.array)).setBuffer(b));
  prim.setAttribute('NORMAL', doc.createAccessor().setType('VEC3').setArray(new Float32Array(g.attributes.normal.array)).setBuffer(b));
  if (['die', 'floor', 'lid', 'logo', 'wall'].includes(p.name))
    prim.setAttribute('TEXCOORD_0', doc.createAccessor().setType('VEC2').setArray(new Float32Array(g.attributes.uv.array)).setBuffer(b));
  const m = doc.createMaterial(p.name);
  if (p.name === 'die') m.setEmissiveTexture(T_DIE).setEmissiveFactor([1, 1, 1]);
  if (p.name === 'floor') m.setBaseColorTexture(T_FLOOR);
  prim.setMaterial(m);
  scene.addChild(doc.createNode(p.name).setMesh(doc.createMesh(p.name).addPrimitive(prim)));
}
await doc.transform(weld(), prune(), meshopt({ encoder: MeshoptEncoder, level: 'high' }));
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS)
  .registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
const glb = await io.writeBinary(doc);
fs.mkdirSync(outDir, { recursive: true });
fs.writeFileSync(path.join(outDir, 'chip_amd.glb'), glb);
fs.writeFileSync(path.join(outDir, 'chip_amd_model.js'),
  '// Generated by scripts/chip/build_amd_model.mjs. 3D model: "AMD Ryzen 7 8745HS Processor 3D Tech Render",\n' +
  '// royalty-free license, materials modified.\n' +
  `window.CHIP_GLB_B64 = "${Buffer.from(glb).toString('base64')}";\n`);
console.log('die texture', Math.round(dieTex.length / 1e3) + ' KB, floor texture', Math.round(floorTex.length / 1e3) + ' KB');
console.log('chip_amd.glb', (glb.byteLength / 1e3).toFixed(0) + ' KB');
