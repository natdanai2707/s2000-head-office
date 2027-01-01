// S-2000 Head Office walk mode. Source of /walk.js (esbuild). Geometry only from model/ (geo.json + geo.bin + objects.json).
// Collision is derived from object types: walkable = slab/stair/site/parking, blockers = wall/glass/window/guard/structure/steel/ + the Phase 3 BIM steel members (not stairs, not plates);
// the architect's old frame (model/old_frames.json) is neither drawn nor collided, except the spiral treads (walkable).
//
// furniture/sanitary/fence/factory/tree. Doors are never blockers (the wall builder already cuts the opening to the door height).
import OPENINGS from './openings.json';
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { computeBoundsTree, acceleratedRaycast } from 'three-mesh-bvh';
import { STEEL_RGB, buildSteel, buildPV, oldFrameCutter, expandedMesh, buildFurniture, perforatedSteel, chainLink } from './steel_build.js';
import { labelLayer, machineItems } from './labels.js';
import { fsLayer } from './fs_layer.js';
import { createTheme, roomsKey } from './theme.js';
THREE.BufferGeometry.prototype.computeBoundsTree = computeBoundsTree;
THREE.Mesh.prototype.raycast = acceleratedRaycast;

const V = window.S2K_VERSION || 'dev';
const qs = new URLSearchParams(location.search);
const OPT = ['C', 'D', 'E', 'F'].includes((qs.get('m') || '').toUpperCase()) ? (qs.get('m') || '').toUpperCase() : '';   // ?m=C|D: feng shui option models (model_c/, model_d/); the current model stays at model/
const BASE = OPT ? `model_${OPT.toLowerCase()}/` : 'model/';
let OPEN = OPENINGS;
if (OPT) { const a = document.querySelector('#title a'); if (a) { a.href = `/${BASE}`; a.textContent = `โมเดล 3D แบบ ${OPT}`; } }                 // option C: door openings of model_c (its own doors only)
const EYE = 1.60, RADIUS = 0.28, STEP = 0.65, SPEED = 2.6, RUN = 5.5;   // STEP 0.65: the SketchUp model has no step at the exterior doors (0.44-0.59 drop)
const WALK = new Set(['slab', 'stair', 'site', 'parking']);
const BLOCK = new Set(['wall', 'steel', 'glass', 'window', 'guard', 'structure_rc', 'steel_placeholder', 'furniture', 'sanitary', 'fence', 'factory', 'machine', 'tree']);
const L2T = (x, y, z) => new THREE.Vector3(x, z, -y);          // local -> three
const T2L = (v) => [v.x, -v.z, v.y];

const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); renderer.setSize(innerWidth, innerHeight);
renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = 1.15;
renderer.shadowMap.enabled = !qs.has('noshadow'); renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.getElementById('app').appendChild(renderer.domElement);
const scene = new THREE.Scene(); scene.background = new THREE.Color(0xbcd3ea);
scene.fog = new THREE.Fog(0xbcd3ea, 120, 400);
const cam = new THREE.PerspectiveCamera(70, innerWidth / innerHeight, 0.05, 1000);
cam.rotation.order = 'YXZ';
const AMB = new THREE.AmbientLight(0xffffff, 1.0), HEMI = new THREE.HemisphereLight(0xeef4ff, 0xa09a90, 1.4);
scene.add(AMB, HEMI);
const sun = new THREE.DirectionalLight(0xfff3e0, 2.4);
sun.position.copy(L2T(-15, 60, 75)); sun.target.position.copy(L2T(13, 12, 0));
sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096);
Object.assign(sun.shadow.camera, { left: -60, right: 60, top: 60, bottom: -60, near: 1, far: 300 }); sun.shadow.bias = -0.0004;
scene.add(sun, sun.target);

let walkMesh, blockMesh, steelMesh = null, META, THEME = null;
const P = new THREE.Vector3();      // feet position (three space)
let yaw = 0, pitch = 0, vy = 0;
const ray = new THREE.Raycaster();

async function load() {
  const [geo, bin, meta, steel, pv, oldf, furn] = await Promise.all([
    fetch(`${BASE}geo.json?v=${V}`).then(r => r.json()), fetch(`${BASE}geo.bin?v=${V}`).then(r => r.arrayBuffer()),
    fetch(`${BASE}objects.json?v=${V}`).then(r => r.json()),
    fetch(`${BASE}steel.json?v=${V}`).then(r => r.json()).catch(() => null), fetch(`${BASE}pv.json?v=${V}`).then(r => r.json()).catch(() => null),
    fetch(`${BASE}old_frames.json?v=${V}`).then(r => r.json()).catch(() => ({ hide: [], narrow_only: [] })),
    fetch(`${BASE}furniture.json?v=${V}`).then(r => r.json()).catch(() => null)]);
  const fsd = await fetch(`${BASE}fengshui.json?v=${V}`).then(r => r.json()).catch(() => ({}));
  THEME = createTheme({ rooms: (fsd[roomsKey(OPT)] || {}).rooms || [] });
  META = meta;
  if (OPT) OPEN = await fetch(`${BASE}openings.json?v=${V}`).then(r => r.json()).catch(() => OPENINGS);
  // Phase 4: the architect's old steel frame is replaced by the designed BIM steel (same rule as /model/: structure/tools/old_frames.py)
  const faceObj = [];
  meta.objects.forEach(o => o.ranges.forEach(([ci, a, c]) => { const arr = faceObj[ci] || (faceObj[ci] = []); for (let i = a; i < a + c; i++) arr[i] = o.id; }));
  const cutOld = oldFrameCutter(oldf);
  const SPIRAL = new Set(meta.objects.filter(o => o.name.startsWith('group_426/group_430/')).map(o => o.id));   // DAE spiral treads stay walkable (the BIM spiral is the same mesh)
  const mats = {};
  for (const [k, m] of Object.entries(geo.mats)) {
    const glass = m.glass >= 1, mesh = m.glass > 0 && m.glass < 1;
    mats[k] = new THREE.MeshStandardMaterial({ color: new THREE.Color(...m.color), roughness: m.rough, metalness: m.metal,
      transparent: glass || mesh, opacity: glass ? 0.3 : mesh ? 0.55 : 1, depthWrite: !(glass || mesh), side: geo.doublesided ? THREE.FrontSide : THREE.DoubleSide,
      emissive: m.emit ? new THREE.Color(...m.color).multiplyScalar(m.emit) : new THREE.Color(0) });
  }
  for (const k of Object.keys(mats)) if (k.startsWith('Metal_Pattern_F')) expandedMesh(mats[k]); else if (k.startsWith('Metal_Pattern_B')) perforatedSteel(mats[k]); else if (k.startsWith('chain_link_mesh')) chainLink(mats[k]);   // see-through expanded metal
  const wg = [], bg = [], sg = [];
  geo.chunks.forEach((ch, ci) => {
    const q = new Uint16Array(bin, ch.p, ch.n * 3); const pos = new Float32Array(ch.n * 3);
    for (let i = 0; i < ch.n; i++) {
      const x = ch.mn[0] + q[i * 3] / 65535 * ch.ex[0], y = ch.mn[1] + q[i * 3 + 1] / 65535 * ch.ex[1], z = ch.mn[2] + q[i * 3 + 2] / 65535 * ch.ex[2];
      pos[i * 3] = x; pos[i * 3 + 1] = z; pos[i * 3 + 2] = -y;
    }
    const idx = ch.b ? new Uint32Array(bin, ch.i, ch.c) : new Uint16Array(bin, ch.i, ch.c);
    let g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setIndex(new THREE.BufferAttribute(idx, 1));
    g = g.toNonIndexed();
    const full = g.getAttribute('position').array, nt = ch.c / 3;
    const vis = cutOld(full, faceObj[ci], nt);                                  // old frame: not drawn
    const col = cutOld(full, faceObj[ci], nt, (oid) => SPIRAL.has(oid));        // old frame: no collision, except the spiral treads
    if (vis) g.setAttribute('position', new THREE.BufferAttribute(vis, 3));
    g.computeVertexNormals();
    const m = new THREE.Mesh(g, mats[ch.k]); m.castShadow = !mats[ch.k].transparent && ch.ty !== 'site'; m.receiveShadow = true; scene.add(m);
    THEME.register(m, ch.ty, ch.k);
    const gc = new THREE.BufferGeometry(); gc.setAttribute('position', new THREE.BufferAttribute(col || full, 3));
    if (WALK.has(ch.ty)) wg.push(gc); else if (BLOCK.has(ch.ty)) bg.push(gc);
  });
  // designed steel: drawn, and every member is an obstacle except the stairs (walked on via the DAE treads) and the connection plates
  if (steel) {
    const base = new THREE.MeshStandardMaterial({ color: new THREE.Color().setRGB(...STEEL_RGB, THREE.SRGBColorSpace), roughness: 0.5, metalness: 0.3, side: THREE.DoubleSide,
      polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 4 });
    THEME.addSteel(base);
    const pmat = new THREE.MeshStandardMaterial({ color: 0x8aa0b8, roughness: 0.5, metalness: 0.3, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 4 });
    for (const it of buildSteel(steel, base, pmat)) {
      it.mesh.castShadow = it.kind === 'member'; it.mesh.receiveShadow = true; scene.add(it.mesh);
      if (it.kind === 'member' && !/stair/i.test(it.data.g)) {
        it.mesh.updateMatrixWorld(true); const gc = it.mesh.geometry.clone().applyMatrix4(it.mesh.matrixWorld);
        if (gc) { const ni = gc.index ? gc.toNonIndexed() : gc; const g2 = new THREE.BufferGeometry(); g2.setAttribute('position', ni.getAttribute('position')); sg.push(g2); }
      }
    }
  }
  if (pv) scene.add(buildPV(pv, new THREE.MeshStandardMaterial({ color: 0x0f2a5c, roughness: 0.25, metalness: 0.4 })));
  // furniture: drawn, and an obstacle with the low rays (a chair seat is never a step)
  if (furn) { const fg = buildFurniture(furn); scene.add(fg); fg.children.forEach(me => { const g2 = new THREE.BufferGeometry(); g2.setAttribute('position', me.geometry.getAttribute('position')); sg.push(g2); }); THEME.attachFurniture(fg, furn, {}, OPEN); }
  const mk = (arr) => { const g = mergeGeometries(arr); g.computeBoundsTree(); const m = new THREE.Mesh(g); m.visible = false; return m; };
  walkMesh = mk(wg); blockMesh = mk(bg); if (sg.length) steelMesh = mk(sg);
  THEME.mountUI(document.getElementById('fs')); THEME.warmLights([HEMI, AMB]); THEME.apply(THEME.current);
  document.getElementById('status').remove();
}

// ---------------------------------------------------------------- physics
const DOWN = new THREE.Vector3(0, -1, 0);
function floorAt(x, z, fromY) {          // highest walkable surface below fromY
  ray.set(new THREE.Vector3(x, fromY, z), DOWN); ray.far = 50; ray.firstHitOnly = true;
  const h = ray.intersectObject(walkMesh, false);
  return h.length ? h[0].point.y : -100;
}
// door openings from the drawing (params doors_1f/2f): hits inside them are ignored, so a door leaf or an uncut wall never seals a room
const inOpening = (p) => { const x = p.x, y = -p.z, z = p.y;
  for (const o of OPEN) { if (z < o.z0 || z > o.z1) continue;
    const u = o.ax === 'x' ? x : y, v = o.ax === 'x' ? y : x;
    if (Math.abs(u - o.c) < 0.40 && v > o.a && v < o.b) return true; }
  return false; };
function blocked(from, dir, dist) {
  for (const hgt of [STEP + 0.05, 1.0, 1.7]) {
    ray.set(new THREE.Vector3(from.x, from.y + hgt, from.z), dir); ray.far = dist + RADIUS; ray.firstHitOnly = false;
    if (ray.intersectObject(blockMesh, false).some(h => !inOpening(h.point))) return true;
  }
  if (steelMesh) for (const hgt of [0.15, 0.45, 1.0, 1.7]) {      // steel is never a step: low rays too (a diagonal at knee height blocks)
    ray.set(new THREE.Vector3(from.x, from.y + hgt, from.z), dir); ray.far = dist + RADIUS; ray.firstHitOnly = true;
    if (ray.intersectObject(steelMesh, false).length) return true;
  }
  return false;
}
function tryMove(dx, dz) {
  const d = Math.hypot(dx, dz); if (d < 1e-6) return false;
  const dir = new THREE.Vector3(dx / d, 0, dz / d);
  if (blocked(P, dir, d)) return false;
  const f = floorAt(P.x + dx, P.z + dz, P.y + STEP + 0.05);
  if (f < -50 || f > P.y + STEP) return false;          // no floor, or a step too high
  P.x += dx; P.z += dz; return true;
}
function step(dt, fwd, side, run) {
  const sp = (run ? RUN : SPEED) * dt;
  const fx = -Math.sin(yaw), fz = -Math.cos(yaw), sx = Math.cos(yaw), sz = -Math.sin(yaw);
  let dx = (fx * fwd + sx * side) * sp, dz = (fz * fwd + sz * side) * sp;
  if (dx || dz) { if (!tryMove(dx, dz)) { tryMove(dx, 0) || tryMove(0, dz); } }
  const f = floorAt(P.x, P.z, P.y + STEP + 0.05);       // gravity / stair following
  if (f > P.y - 0.02) { P.y = f; vy = 0; } else { vy -= 9.8 * dt; P.y = Math.max(f, P.y + vy * dt); if (P.y === f) vy = 0; }
}
function teleport(x, y, yawDeg = 0, z) {
  const t = L2T(x, y, 0); P.set(t.x, (z ?? 20) + 0.0, t.z);
  P.y = floorAt(P.x, P.z, (z ?? 20) + STEP + 0.05); yaw = THREE.MathUtils.degToRad(yawDeg); pitch = 0; vy = 0;
}

// ---------------------------------------------------------------- input
const keys = {};
addEventListener('keydown', e => keys[e.code] = true); addEventListener('keyup', e => keys[e.code] = false);
const cv = renderer.domElement;
let FSL = null;
function fsPick(cx, cy) { if (!FSL) return false; const r = new THREE.Raycaster(); r.setFromCamera(new THREE.Vector2(cx / innerWidth * 2 - 1, -(cy / innerHeight) * 2 + 1), cam); return FSL.pick(r); }
cv.addEventListener('click', (e) => { if (document.pointerLockElement !== cv && fsPick(e.clientX, e.clientY)) return; if (!matchMedia('(pointer:coarse)').matches) cv.requestPointerLock?.(); });
addEventListener('mousemove', e => { if (document.pointerLockElement === cv) { yaw -= e.movementX * 0.0025; pitch = Math.max(-1.4, Math.min(1.4, pitch - e.movementY * 0.0025)); } });
// touch: left half joystick, right half look
let joy = null, look = null, jx = 0, jy = 0;
const stick = document.getElementById('stick'), knob = document.getElementById('knob');
cv.addEventListener('touchstart', e => { for (const t of e.changedTouches) {
  if (t.clientX < innerWidth / 2 && !joy) { joy = { id: t.identifier, x: t.clientX, y: t.clientY }; stick.style.display = 'block'; stick.style.left = (t.clientX - 50) + 'px'; stick.style.top = (t.clientY - 50) + 'px'; }
  else if (!look) look = { id: t.identifier, x: t.clientX, y: t.clientY, x0: t.clientX, y0: t.clientY, t0: performance.now() }; } e.preventDefault(); }, { passive: false });
cv.addEventListener('touchmove', e => { for (const t of e.changedTouches) {
  if (joy && t.identifier === joy.id) { jx = Math.max(-1, Math.min(1, (t.clientX - joy.x) / 45)); jy = Math.max(-1, Math.min(1, (t.clientY - joy.y) / 45)); knob.style.transform = `translate(${jx * 30}px,${jy * 30}px)`; }
  if (look && t.identifier === look.id) { yaw -= (t.clientX - look.x) * 0.005; pitch = Math.max(-1.4, Math.min(1.4, pitch - (t.clientY - look.y) * 0.005)); look.x = t.clientX; look.y = t.clientY; } }
  e.preventDefault(); }, { passive: false });
cv.addEventListener('touchend', e => { for (const t of e.changedTouches) {
  if (joy && t.identifier === joy.id) { joy = null; jx = jy = 0; stick.style.display = 'none'; knob.style.transform = ''; }
  if (look && t.identifier === look.id) { if (Math.hypot(t.clientX - look.x0, t.clientY - look.y0) < 8 && performance.now() - look.t0 < 350) fsPick(t.clientX, t.clientY); look = null; } } });

export const SPOTS = {   // [x, y, yaw deg (0 = toward the factory / +y), label, floor level]
  start: [13.0, -6.5, 0, 'หน้าบันไดวน', 0], entrance: [13.6, 2.2, 0, 'ทางเข้าหลัก', 0.15], common: [13.6, 15.0, 180, 'กลางโถง', 0.6],
  f2: [10.75, 3.0, 0, 'ชานชั้น 2', 3.7], ceo: [26.0, 4.5, 180, 'CEO 30', 3.7], meeting: [4.0, 3.5, 90, 'ห้องประชุม 2F', 3.7],
  eng: [4.0, 10.0, 0, 'Engineering', 0.6], factory: [13.6, 28.0, 180, 'ฝั่งโรงงาน', 0], fab: [21.0, 47.5, 0, 'ในโรงงาน', 0.1],
};
if (OPT) Object.assign(SPOTS, {   // option C: rooms and stairs moved
  f2: [12.5, 5.4, 270, 'ทางเดินชั้น 2', 3.7], ceo: [12.4, 4.0, 180, 'CEO 30', 3.7], meeting: [20.0, 5.4, 270, 'ห้องประชุม 2F', 3.7],
  stair: [15.0, 8.2, 90, 'บันไดหลักใหม่', 0.6], spiral: [-2.8, 7.4, 180, 'บันไดวนใหม่', 0.0], acc: OPT === 'D' || OPT === 'E' || OPT === 'F' ? [20.5, 10.0, 270, 'บัญชี', 0.6] : [20.5, 18.4, 270, 'บัญชี', 0.6] });
const clock = new THREE.Clock(); let camY = null;
load().then(() => {
  const s = qs.get('spot') || 'start'; const sp = SPOTS[s] || SPOTS.start; teleport(sp[0], sp[1], sp[2], sp[4]);
  if (qs.has('at')) { const a = qs.get('at').split(',').map(Number); teleport(a[0], a[1], a[2] || 0, a[3]); if (a[4]) pitch = THREE.MathUtils.degToRad(a[4]); }
  // feng shui layout layer (design/fengshui): ?fs=O|A|B|C, buttons in #fs
  fetch(`${BASE}fengshui.json?v=${V}`).then(r => r.json()).then(d => {
    FSL = fsLayer(scene, d); const bx = document.getElementById('fs'); if (!bx) return;
    const btns = [['', 'ปิด'], ['O', 'เดิม'], ['A', 'A'], ['B', 'B'], ['C', 'C'], ['D', 'D'], ['E', 'E']].map(([k, t]) => { const b = document.createElement('button'); b.textContent = t; b.dataset.k = k;
      b.onclick = () => { FSL.set(k); btns.forEach(x => x.classList.toggle('on', x === b)); }; bx.appendChild(b); return b; });
    const ms = document.createElement('span'); ms.textContent = 'แบบ 3D'; bx.prepend(ms);
    [['', 'ปัจจุบัน'], ['C', 'C ใหม่'], ['D', 'D (C + ปีกเหนือ A)'], ['E', 'E (D + โถงแอร์)'], ['F', 'F (D + โถงลมโกรก)']].reverse().forEach(([k, t]) => { const b = document.createElement('button'); b.textContent = t; b.classList.toggle('on', k === OPT);
      b.onclick = () => { if (k === OPT) return; const u = new URLSearchParams(location.search); if (k) u.set('m', k); else u.delete('m'); u.delete('fs'); location.search = u.toString(); };
      ms.after(b); });
    const k0 = (qs.get('fs') || '').toUpperCase(); const b0 = btns.find(b => b.dataset.k === k0) || btns[0]; b0.click(); window.S2K_FS = true;
  }).catch(() => {});
  const box = document.getElementById('spots');
  for (const [k, v] of Object.entries(SPOTS)) { const b = document.createElement('button'); b.textContent = v[3]; b.onclick = () => teleport(v[0], v[1], v[2], v[4]); box.appendChild(b); }
  if (qs.has('shot')) document.querySelectorAll('.panel').forEach(p => p.style.display = 'none');
  const LBL = labelLayer();
  fetch(`${BASE}labels.json?v=${V}`).then(r => r.json()).then(d => LBL.set(machineItems(d, 28))).catch(() => {});
  window.S2K_READY = true;
  renderer.setAnimationLoop(() => {
    const dt = Math.min(clock.getDelta(), 0.05);
    const fwd = (keys.KeyW || keys.ArrowUp ? 1 : 0) - (keys.KeyS || keys.ArrowDown ? 1 : 0) - jy;
    const side = (keys.KeyD || keys.ArrowRight ? 1 : 0) - (keys.KeyA || keys.ArrowLeft ? 1 : 0) + jx;
    if (keys.KeyQ) yaw += 1.6 * dt; if (keys.KeyE) yaw -= 1.6 * dt;
    step(dt, fwd, side, keys.ShiftLeft || keys.ShiftRight);
    // smooth eye height: glide up and down stairs instead of jumping riser by riser
    if (camY === null || Math.abs(P.y - camY) > 1.2) camY = P.y; else camY += (P.y - camY) * Math.min(1, dt * 6);
    cam.position.set(P.x, camY + EYE, P.z); cam.rotation.set(pitch, yaw, 0);
    const l = T2L(P); document.getElementById('pos').textContent = `x ${l[0].toFixed(1)}  y ${l[1].toFixed(1)}  ระดับ +${l[2].toFixed(2)}`;
    renderer.render(scene, cam); LBL.update(cam); if (FSL) FSL.update(cam);
  });
});
addEventListener('resize', () => { cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix(); renderer.setSize(innerWidth, innerHeight); });

// ---------------------------------------------------------------- bot API (design/walk-tools/bot_test.py)
window.S2K_WALK = {
  teleport, pos: () => T2L(P),
  probe(x, y, z, dx, dy) {   // which collision mesh stops a step from (x,y) toward (dx,dy): [mesh, height, local hit]
    const t = L2T(x, y, 0), d = L2T(dx, dy, 0).normalize(), res = [];
    for (const [nm, mesh, hs] of [['block', blockMesh, [STEP + 0.05, 1.0, 1.7]], ['steel', steelMesh, [0.15, 0.45, 1.0, 1.7]]]) {
      if (!mesh) continue;
      for (const hg of hs) { ray.set(new THREE.Vector3(t.x, z + hg, t.z), d); ray.far = 1.0; ray.firstHitOnly = true;
        const hit = ray.intersectObject(mesh, false); if (hit.length) res.push([nm, hg, T2L(hit[0].point).map(v => +v.toFixed(2)), +hit[0].distance.toFixed(2)]); }
    }
    const f = floorAt(t.x, t.z, z + STEP + 0.05); res.push(['floor', +f.toFixed(2)]); return res;
  },
  floors(box, h, zs) {        // floor levels found on a grid: [[x, y, z], ...] for every z in zs present at that point (within 0.12)
    const out = [];
    for (let x = box[0]; x <= box[1]; x += h) for (let y = box[2]; y <= box[3]; y += h) {
      const t = L2T(x, y, 0);
      for (const z of zs) { const f = floorAt(t.x, t.z, z + 0.3); if (Math.abs(f - z) < 0.12) out.push([+x.toFixed(2), +y.toFixed(2), z]); }
    }
    return out;
  },
  reach(x0, y0, z0, box, h = 0.35, maxStates = 60000) {   // flood fill with the walker's own collision (stairs included); returns visited local points
    const key = (x, y, z) => `${Math.round(x / h)},${Math.round(y / h)},${Math.round(z * 3)}`;
    const seen = new Set(), out = [], q = [];
    const t0 = L2T(x0, y0, 0); P.set(t0.x, z0, t0.z); P.y = floorAt(P.x, P.z, z0 + STEP + 0.05);
    q.push([x0, y0, P.y]); seen.add(key(x0, y0, P.y));
    while (q.length && out.length < maxStates) {
      const [x, y, z] = q.shift(); out.push([+x.toFixed(2), +y.toFixed(2), +z.toFixed(2)]);
      for (const [dx, dy] of [[h, 0], [-h, 0], [0, h], [0, -h]]) {
        const nx = x + dx, ny = y + dy; if (nx < box[0] || nx > box[1] || ny < box[2] || ny > box[3]) continue;
        const t = L2T(x, y, 0); P.set(t.x, z, t.z); let ok = true;
        for (let k = 0; k < 4 && ok; k++) {                    // 4 sub-steps, then settle on the floor (stairs, small drops)
          const d = L2T(dx / 4, dy / 4, 0); ok = tryMove(d.x, d.z);
          if (ok) { const f = floorAt(P.x, P.z, P.y + STEP + 0.05); if (f < -50 || P.y - f > 1.0) ok = false; else P.y = f; }
        }
        if (!ok) continue;
        const kk = key(nx, ny, P.y); if (seen.has(kk)) continue; seen.add(kk); q.push([nx, ny, P.y]);
      }
    }
    return out;
  },
  walkTo(x, y, maxSteps = 2000) {           // straight walk toward a local point, 1/30 s steps, returns final local pos
    let last = 0, stuck = 0;
    for (let i = 0; i < maxSteps; i++) {
      const t = L2T(x, y, 0); const dx = t.x - P.x, dz = t.z - P.z; const d = Math.hypot(dx, dz);
      if (d < 0.12) break;
      yaw = Math.atan2(-dx, -dz); step(1 / 30, Math.min(1, d / 0.05), 0, false);
      if (Math.abs(d - last) < 1e-4) { if (++stuck > 20) break; } else stuck = 0; last = d;
    }
    return T2L(P);
  },
};
