// S-2000 Head Office 3D viewer (orbit, level cut, layers, measure, metadata). Source of model/app.js (esbuild).
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { STEEL_RGB, buildSteel, buildPV, oldFrameCutter, expandedMesh, buildFurniture, perforatedSteel, chainLink } from './steel_build.js';
import { labelLayer, machineItems } from './labels.js';
import { createTheme, roomsKey } from './theme.js';

const V = window.S2K_VERSION || 'dev';
const qs = new URLSearchParams(location.search);
if (qs.has('export')) window.S2K_CHAIRS = [];                // render export: chairs become placements, not meshes
const SHOT = qs.has('shot');
const T = (x, y, z) => new THREE.Vector3(x, z, -y);           // local (x along road, y to factory, z up) -> three

const TYPE_TH = {
  site: 'พื้นที่', tree: 'ต้นไม้', fence: 'รั้ว', factory: 'โรงงานเดิม', machine: 'เครื่องจักร', parking: 'ที่จอด', slab: 'พื้น', wall: 'ผนัง', glass: 'กระจก', window: 'หน้าต่าง', door: 'ประตู',
  stair: 'บันได', guard: 'ราวกันตก', roof: 'หลังคา', ceiling: 'ฝ้า', steel_placeholder: 'เหล็ก (ชั่วคราว)', steel: 'โครงเหล็ก', structure_rc: 'เสา/ผนัง ค.ส.ล.',
  furniture: 'เฟอร์นิเจอร์', sanitary: 'สุขภัณฑ์', sign: 'ป้าย S 2000'
};
export const VIEWS = {
  p11: { pos: [-38, -48, 42], tgt: [12, 12, 2], fov: 28, th: 'มุมสูง (หน้า 11)' },
  p12: { pos: [-46, -12.5, 1.7], tgt: [10, 2, 4.5], fov: 45, th: 'ริมรั้ว (หน้า 12)' },
  p16: { pos: [-21, 14, 1.6], tgt: [2, 8.5, 2.8], fov: 50, th: 'ข้างที่จอด (หน้า 16)' },
  p18: { pos: [-1, -6.5, 1.5], tgt: [14, 1.5, 5.0], fov: 55, th: 'ใต้ bar (หน้า 18)' },
  p20: { pos: [13.65, -42, 4.0], tgt: [13.65, 0, 4.0], fov: 22, hide: ['tree', 'fence'], th: 'รูปด้านหน้า (หน้า 20)' },
  p22: { pos: [13.6, 42, 1.6], tgt: [13.6, 15, 4.0], fov: 50, th: 'จากโรงงาน (หน้า 22)' },
  bar: { pos: [13.65, -30, 5.2], tgt: [13.65, 0, 5.2], fov: 30, hide: ['tree', 'fence'], th: 'bar ด้านหน้า' },
  obl: { pos: [-9, -14, 11], tgt: [10, 2, 5], fov: 45, th: 'bar มุมเฉียง' },
  end: { pos: [-9, 3, 5], tgt: [-1.9, 3, 5], fov: 50, th: 'ผนังปลาย bar' },
  p24: { pos: [16.5, 21, 1.75], tgt: [10.6, 9, 2.6], fov: 60, th: 'ในโถง (หน้า 24)' },
  p19: { pos: [8.6, 2.2, 1.6], tgt: [16.5, -2.0, 2.4], fov: 62, th: 'ใต้ bar มองบันไดวน (หน้า 19)' },
  p23: { pos: [13.6, 4.0, 1.6], tgt: [13.6, 20, 2.6], fov: 62, th: 'ทางเข้าหลัก มองโถง (หน้า 23)' },
  plan: { pos: [12.6, 9.0, 62], tgt: [12.6, 10.6, 0], fov: 32, th: 'มองลงผัง (ใช้คู่กับตัดระดับ)' },
};

const app = document.getElementById('app');
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setSize(innerWidth, innerHeight);
renderer.toneMapping = THREE.NeutralToneMapping;
renderer.toneMappingExposure = +(qs.get('exp') || 1.2);
renderer.localClippingEnabled = true;
renderer.shadowMap.enabled = !qs.has('noshadow');
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
app.appendChild(renderer.domElement);
const scene = new THREE.Scene();
scene.background = new THREE.Color(0xbcd3ea);
const cam = new THREE.PerspectiveCamera(45, innerWidth / innerHeight, 0.3, 2000);   // near 0.3: depth precision (no flicker)
const ctl = new OrbitControls(cam, renderer.domElement);
ctl.enableDamping = true;
// floor plans: orthographic top view, local +y (to the factory) up the screen
const ocam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 400); ocam.up.set(0, 0, -1);
const octl = new OrbitControls(ocam, renderer.domElement); octl.enableRotate = false; octl.screenSpacePanning = true; octl.enabled = false;
let ELEV = false, ACTIVE = cam, PLAN = null, LBL = null, LAB = null, THEME = null;
const HEMI = new THREE.HemisphereLight(0xeef4ff, 0xa09a90, 2.0), AMB = new THREE.AmbientLight(0xffffff, 0.6);
scene.add(HEMI, AMB);
// sun: afternoon, from the west (+y local = factory side), high (Hat Yai ~7 N)
const sun = new THREE.DirectionalLight(0xfff3e0, 2.6);
sun.position.copy(T(-15, 60, 75)); sun.target.position.copy(T(13, 12, 0));
sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096);
Object.assign(sun.shadow.camera, { left: -70, right: 70, top: 70, bottom: -70, near: 1, far: 300 });
sun.shadow.bias = -0.0004; scene.add(sun, sun.target);
const clip = new THREE.Plane(new THREE.Vector3(0, -1, 0), 1000);

const ui = (id) => document.getElementById(id);
const status = ui('status');
async function load() {
  const [geo, bin, meta, fsd] = await Promise.all([
    fetch(`geo.json?v=${V}`).then(r => r.json()),
    fetch(`geo.bin?v=${V}`).then(r => r.arrayBuffer()),
    fetch(`objects.json?v=${V}`).then(r => r.json()),
    fetch(`fengshui.json?v=${V}`).then(r => r.json()).catch(() => ({})),
  ]);
  // interior palettes (theme.js): rooms of this option tell inside from outside
  const opt = (location.pathname.match(/model_([cdef])\//i) || [])[1];
  THEME = createTheme({ rooms: (fsd[roomsKey(opt)] || {}).rooms || [] });
  const mats = {};
  for (const [k, m] of Object.entries(geo.mats)) {
    const glass = m.glass >= 1, mesh = m.glass > 0 && m.glass < 1;
    mats[k] = new THREE.MeshStandardMaterial({
      color: new THREE.Color(...m.color), roughness: m.rough, metalness: m.metal,
      transparent: glass || mesh, opacity: glass ? 0.32 : mesh ? 0.55 : 1, depthWrite: !(glass || mesh),
      side: geo.doublesided ? THREE.FrontSide : THREE.DoubleSide, clippingPlanes: [clip],
      emissive: m.emit ? new THREE.Color(...m.color).multiplyScalar(m.emit) : new THREE.Color(0),
    });
  }
  for (const k of Object.keys(mats)) mats[k].name = k;
  for (const k of Object.keys(mats)) if (k.startsWith('Metal_Pattern_F')) expandedMesh(mats[k]); else if (k.startsWith('Metal_Pattern_B')) perforatedSteel(mats[k]); else if (k.startsWith('chain_link_mesh')) chainLink(mats[k]);   // see-through expanded metal
  const faceObj = [];
  meta.objects.forEach(o => o.ranges.forEach(([ci, a, c]) => {
    const arr = faceObj[ci] || (faceObj[ci] = []);
    for (let i = a; i < a + c; i++) arr[i] = o.id;
  }));
  const groups = {};
  // the architect's steel of the new building (the existing factory frame, y > 31.5, stays)
  // the architect's structural members replaced by the BIM steel: explicit list from structure/tools/old_frames.py (report structure/out/OLD_FRAMES.md).
  // Walls, the 2F slab, louver blades, gable infill and roof sheets drawn in the steel colour are architecture and stay.
  const OLDF = await fetch(`old_frames.json?v=${V}`).then(r => r.json()).catch(() => ({ hide: [], narrow_only: [] }));
  const cutOld = oldFrameCutter(OLDF);
  geo.chunks.forEach((ch, ci) => {
    const q = new Uint16Array(bin, ch.p, ch.n * 3);
    const pos = new Float32Array(ch.n * 3);
    for (let i = 0; i < ch.n; i++) {
      const x = ch.mn[0] + q[i * 3] / 65535 * ch.ex[0], y = ch.mn[1] + q[i * 3 + 1] / 65535 * ch.ex[1], z = ch.mn[2] + q[i * 3 + 2] / 65535 * ch.ex[2];
      pos[i * 3] = x; pos[i * 3 + 1] = z; pos[i * 3 + 2] = -y;
    }
    const idx = ch.b ? new Uint32Array(bin, ch.i, ch.c) : new Uint16Array(bin, ch.i, ch.c);
    let g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setIndex(new THREE.BufferAttribute(idx, 1));
    g = g.toNonIndexed(); g.computeVertexNormals();
    const m = new THREE.Mesh(g, mats[ch.k]);
    const opaque = !mats[ch.k].transparent;
    m.castShadow = opaque && ch.ty !== 'site' && ch.ty !== 'parking'; m.receiveShadow = true;
    m.userData = { ci, ty: ch.ty };
    // faces of DAE steel objects in other materials (e.g. aluminium faces of an old diagonal): a copy of the positions with those triangles collapsed
    if (faceObj[ci]) {
      const cut = cutOld(g.attributes.position.array, faceObj[ci], ch.c / 3);
      if (cut) m.userData.posCut = { full: g.attributes.position, cut: new THREE.BufferAttribute(cut, 3) };
    }
    scene.add(m); (groups[ch.ty] || (groups[ch.ty] = [])).push(m);
    THEME.register(m, ch.ty, ch.k);
  });
  status.remove();
  return { meta, faceObj, groups };
}


// ---------------- Phase 3 steel BIM layer (model/steel.json from structure/tools/web_export.py)
const utilColor = (u) => u == null ? 0x9ca3af : u < 0.5 ? 0x16a34a : u < 0.75 ? 0xeab308 : u <= 0.9 ? 0xf97316 : 0xdc2626;
let STEEL = null;
async function loadSteel() {
  if (STEEL) return STEEL;
  const d = await fetch(`steel.json?v=${V}`).then(r => r.json());
  const root = new THREE.Group(); root.visible = false; scene.add(root);
  // polygonOffset: BIM steel sits a hair behind the architecture where they touch (joist tops = floor top +3.59) so the floor never flickers
  const OFS = { polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 4 };
  const mats = new Map(); const base = new THREE.MeshStandardMaterial({ color: new THREE.Color().setRGB(...STEEL_RGB, THREE.SRGBColorSpace), roughness: 0.5, metalness: 0.3, clippingPlanes: [clip], side: THREE.DoubleSide, ...OFS });
  base.name = 'steel_bim';
  const pmat = new THREE.MeshStandardMaterial({ color: 0x8aa0b8, roughness: 0.5, metalness: 0.3, clippingPlanes: [clip], ...OFS });
  const meshes = [];
  THEME.addSteel(base);
  for (const it of buildSteel(d, base, pmat)) { it.mesh.castShadow = it.kind === 'member'; root.add(it.mesh); meshes.push(it.mesh); }
  STEEL = { root, meshes, base, d, utilMode: false,
    setUtil(on) { this.utilMode = on; for (const me of meshes) { const s = me.userData.steel; if (!s) continue;
      if (!on) { me.material = base; continue; } const c = utilColor(s.u); if (!mats.has(c)) mats.set(c, new THREE.MeshStandardMaterial({ color: c, roughness: 0.6, clippingPlanes: [clip], side: THREE.DoubleSide, ...OFS })); me.material = mats.get(c); } } };
  return STEEL;
}
function steelInfo(s) {
  const u = s.u == null ? '-' : s.u.toFixed(2);
  return `<b>${s.pos}${s.part ? ' · part ' + s.part : ''}${s.asm ? ' · assembly ' + s.asm : ''}</b><br>${s.g} · ${s.role}<br>หน้าตัด <b>${s.prof}</b><br>` +
    `ความยาว ${s.cut ? 'ตัด ' + s.cut.toFixed(3) + ' ม. (c/l ' + s.L.toFixed(2) + ')' : s.L.toFixed(2) + ' ม.'} · น้ำหนัก ${s.kg.toFixed(0)} กก.<br>` +
    `utilization <b style="color:#${utilColor(s.u).toString(16).padStart(6, '0')}">${u}</b>${s.gov ? ' · ' + s.gov : ''}${s.combo ? '<br>' + s.combo : ''}<br>grid ${s.grid} · ที่มา ${s.src}`;
}

function setView(k) {
  const v = VIEWS[k]; if (!v) return;
  cam.fov = v.fov; cam.updateProjectionMatrix();
  cam.position.copy(T(...v.pos)); ctl.target.copy(T(...v.tgt)); ctl.update();
}

load().then(async ({ meta, faceObj, groups }) => {
  const info = ui('info');
  // views
  const vbox = ui('views');
  // phone: camera views fold behind one button so they never cover the model (plan buttons stay)
  const narrow = () => innerWidth <= 700;
  const vt = document.createElement('button'); vt.className = 'vt'; vbox.appendChild(vt);
  const fold = (f) => { vbox.classList.toggle('fold', f); vt.textContent = f ? 'มุมกล้อง ▾' : 'ซ่อนมุมกล้อง ▴'; };
  vt.onclick = () => fold(!vbox.classList.contains('fold')); fold(narrow());
  for (const [k, v] of Object.entries(VIEWS)) {
    const b = document.createElement('button'); b.className = 'vw'; b.textContent = v.th; b.onclick = () => { exitPlan(); setView(k); if (narrow()) fold(true); }; vbox.appendChild(b);
  }
  // info box: never over the model on a phone (sits just above the layer bar), tap to close
  new MutationObserver(() => {
    if (!info.innerHTML) return;
    if (narrow()) { const r = ui('layers').getBoundingClientRect(); info.style.bottom = (innerHeight - r.top + 6) + 'px'; } else info.style.bottom = '';
  }).observe(info, { childList: true, characterData: true, subtree: true });
  // layers
  const lbox = ui('layers');
  const hidden = new Set([...(qs.get('hide') || '').split(',').filter(Boolean), ...((VIEWS[qs.get('view')] || {}).hide || [])]);
  const LB = {};
  for (const ty of Object.keys(TYPE_TH)) {
    if (!groups[ty]) continue;
    const b = document.createElement('button'); b.textContent = TYPE_TH[ty]; b.className = hidden.has(ty) ? '' : 'on';
    const apply = () => groups[ty].forEach(m => m.visible = !hidden.has(ty));
    const set = (show) => { show ? hidden.delete(ty) : hidden.add(ty); b.className = show ? 'on' : ''; apply(); };
    b.onclick = () => set(hidden.has(ty));
    LB[ty] = set; apply(); lbox.appendChild(b);
  }
  // steel BIM layer
  const sb = document.createElement('button'); sb.textContent = 'เหล็ก BIM'; lbox.appendChild(sb);
  const ub = document.createElement('button'); ub.textContent = 'สี utilization'; ub.style.display = 'none'; lbox.appendChild(ub);
  const showSteel = async (on, say) => {
    const st = await loadSteel(); st.root.visible = on; sb.className = on ? 'on' : ''; ub.style.display = on ? '' : 'none';
    // every face of the architect's steel objects goes, whatever material or group it was sorted into; the existing factory stays
    for (const ty of Object.keys(groups)) groups[ty].forEach(m => {
      if (m.userData.posCut) { m.geometry.setAttribute('position', on ? m.userData.posCut.cut : m.userData.posCut.full); m.geometry.computeBoundingSphere(); }
    });
    if (on && say) info.innerHTML = `<b>เหล็ก BIM (Phase 3)</b><br>${st.d.members.length} ชิ้น + ${st.d.plates.length} เพลท · ${(st.d.total_kg / 1000).toFixed(1)} ตัน<br>คลิกชิ้นเหล็กดูหน้าตัด ความยาว น้ำหนัก utilization`;
  };
  sb.onclick = () => showSteel(!(STEEL && STEEL.root.visible), true);
  ub.onclick = () => { STEEL.setUtil(!STEEL.utilMode); ub.className = STEEL.utilMode ? 'on' : '';
    if (STEEL.utilMode) info.innerHTML = 'utilization: <span style="color:#16a34a">■</span> &lt;0.50 <span style="color:#eab308">■</span> 0.50-0.75 <span style="color:#f97316">■</span> 0.75-0.90 <span style="color:#dc2626">■</span> &gt;0.90'; };
  // PV panels (structure/tools/pv_layout.py -> model/pv.json)
  const pvb = document.createElement('button'); pvb.textContent = 'โซลาร์'; lbox.appendChild(pvb); let PV = null;
  const showPV = async (on) => {
    if (!PV) {
      const d = await fetch(`pv.json?v=${V}`).then(r => r.json());
      PV = buildPV(d, new THREE.MeshStandardMaterial({ color: 0x0f2a5c, roughness: 0.25, metalness: 0.4, clippingPlanes: [clip] })); scene.add(PV);
    }
    PV.visible = on; pvb.className = on ? 'on' : '';
  };
  pvb.onclick = () => showPV(!(PV && PV.visible));
  if (qs.get('pv') !== '0') showPV(true);
  // furniture (design/tools/furniture.py -> model/furniture.json)
  const fub = document.createElement('button'); fub.textContent = 'เฟอร์นิเจอร์'; lbox.appendChild(fub); let FU = null;
  const showFU = async (on) => {
    if (!FU) { const d = await fetch(`furniture.json?v=${V}`).then(r => r.json()); FU = buildFurniture(d, { clippingPlanes: [clip] }); scene.add(FU); const op = await fetch(`openings.json?v=${V}`).then(r => r.json()).catch(() => []); THEME.attachFurniture(FU, d, { clippingPlanes: [clip] }, op); }
    FU.visible = on; fub.className = on ? 'on' : '';
  };
  fub.onclick = () => showFU(!(FU && FU.visible));
  // interior palette picker (theme.js)
  THEME.mountUI(lbox); THEME.warmLights([HEMI, AMB]); THEME.apply(THEME.current);
  const fuReady = qs.get('furn') !== '0' ? showFU(true) : Promise.resolve();
  if (qs.get('steel') !== '0') showSteel(true).then(() => { if (qs.get('steel') === 'util') ub.onclick(); });
  // level cut
  const cut = ui('cut'), cutv = ui('cutv');
  const setCut = (h) => { clip.constant = h >= 9.9 ? 1000 : h; cutv.textContent = h >= 9.9 ? 'ไม่ตัด' : `+${(+h).toFixed(2)}`; };
  cut.oninput = () => setCut(+cut.value);
  ui('cut1').onclick = () => { cut.value = 2.6; setCut(2.6); };
  ui('cut2').onclick = () => { cut.value = 5.6; setCut(5.6); };
  if (qs.has('cut')) { cut.value = qs.get('cut'); setCut(+qs.get('cut')); }
  // ---- floor plans (model/labels.json from design/tools/plan_labels.py) + machine labels
  LBL = labelLayer();
  LAB = await fetch(`labels.json?v=${V}`).then(r => r.json()).catch(() => null);
  const pbox = ui('views'); const pfirst = pbox.firstChild; const PB = {};
  const mLabels3D = () => LBL.set(LAB && !hidden.has('machine') ? machineItems(LAB, 45) : []);
  const fitPlan = () => {
    // fit w x h into the screen between the top buttons and the bottom bars; the plan centre sits in the middle of that band
    const p = LAB.plans[PLAN], W = innerWidth, H = innerHeight, rv = ui('views').getBoundingClientRect(), rl = ui('layers').getBoundingClientRect(), top = rv.height ? rv.bottom + 8 : 24, bot = rl.height ? H - rl.top + 8 : 24;
    const s = Math.max(p.w / W, p.h / Math.max(120, H - top - bot)), dy = (top - bot) / 2 * s;
    Object.assign(ocam, { left: -W / 2 * s, right: W / 2 * s, top: H / 2 * s + dy, bottom: -H / 2 * s + dy }); ocam.updateProjectionMatrix();
  };
  window.S2K_PLAN = (k) => {
    const p = LAB.plans[k]; PLAN = k; ACTIVE = ocam; ctl.enabled = false; octl.enabled = true; ocam.zoom = 1; fitPlan();
    ocam.position.copy(T(p.c[0], p.c[1], 80)); octl.target.copy(T(p.c[0], p.c[1], 0)); ocam.lookAt(octl.target); octl.update();
    cut.value = p.cut; setCut(p.cut); sun.castShadow = false;
    for (const [q, b] of Object.entries(PB)) b.className = q === k ? 'on' : '';
    if (p.fl === 'F') {
      if (hidden.has('machine')) LB.machine(true);
      LBL.set(qs.get('lb') === 'num' ? LAB.machines.map(m => ({ x: m.x, y: m.y, z: m.z + 0.35, html: `<b style="margin:0">${m.no}</b>` })) : machineItems(LAB));
      info.innerHTML = '<b>เครื่องจักรในโรงงาน</b> (แปลน BP.01-12-69)<br>' + LAB.legend.map(l => `<b style="color:#e5731a">${l.no}</b> ${l.n} × ${l.q}`).join('<br>') + `<br>รวม ${LAB.legend.reduce((a, l) => a + l.q, 0)} เครื่อง · เครน 5 ตัน 4 ตัว (ไม่ได้ทำโมเดล)`;
    } else {
      LBL.set(LAB.rooms.filter(r => r.fl === p.fl).map(r => ({ x: r.x, y: r.y, z: r.z, cls: 'room', html: `${r.n}${r.a ? `<small>${r.a} ตร.ม.</small>` : ''}` })));
      info.innerHTML = `<b>${p.th}</b><br>ตัดระดับ +${p.cut.toFixed(2)} · ลากเพื่อเลื่อน · scroll/pinch ซูม`;
    }
  };
  function exitPlan() {
    if (!PLAN) return; PLAN = null; ACTIVE = cam; ctl.enabled = true; octl.enabled = false; sun.castShadow = true;
    cut.value = 10; setCut(10); info.innerHTML = ''; for (const b of Object.values(PB)) b.className = ''; mLabels3D();
  }
  window.S2K_EXIT_PLAN = exitPlan;
  if (LAB) {
    for (const [k, p] of Object.entries(LAB.plans)) { const b = document.createElement('button'); b.textContent = p.th; b.onclick = () => window.S2K_PLAN(k); b.dataset.plan = 1; pbox.insertBefore(b, pfirst); PB[k] = b; }
    const b3 = document.createElement('button'); b3.textContent = '3D'; b3.onclick = exitPlan; b3.dataset.plan = 1; pbox.insertBefore(b3, pfirst);
    mLabels3D(); if (LB.machine) { const o = LB.machine; LB.machine = (show) => { o(show); if (!PLAN) mLabels3D(); }; ui('layers').querySelectorAll('button').forEach(b => { if (b.textContent === TYPE_TH.machine) b.onclick = () => LB.machine(hidden.has('machine')); }); }
    addEventListener('resize', () => { if (PLAN) fitPlan(); });
  }
  // pick + measure
  info.onclick = () => { info.innerHTML = ''; }; const ray = new THREE.Raycaster(); const ndc = new THREE.Vector2();
  let measuring = false, pts = [], mline = null;
  ui('measure').onclick = (e) => { measuring = !measuring; e.target.className = measuring ? 'on' : ''; pts = []; if (mline) scene.remove(mline); info.textContent = measuring ? 'คลิกจุดที่ 1' : ''; };
  let down = null;
  renderer.domElement.addEventListener('pointerdown', e => down = [e.clientX, e.clientY]);
  renderer.domElement.addEventListener('pointerup', e => {
    if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 5) return;
    ndc.set(e.clientX / innerWidth * 2 - 1, -e.clientY / innerHeight * 2 + 1); ray.setFromCamera(ndc, ACTIVE);
    const hits = ray.intersectObjects(scene.children.filter(o => (o.isMesh || o.isGroup) && o.visible), true).filter(h => h.point.y <= clip.constant + 1e-3);
    if (!hits.length) return;
    const visHits = hits.filter(x => { let o = x.object; while (o) { if (!o.visible) return false; o = o.parent; } return true; });
    if (!visHits.length) return;
    const h = visHits[0]; const p = h.point; const loc = [p.x, -p.z, p.y];
    if (!measuring && h.object.userData.steel) { info.innerHTML = steelInfo(h.object.userData.steel); return; }
    if (!measuring && h.object.userData.pv) { const p = h.object.userData.pv; info.innerHTML = `<b>แผงโซลาร์ ${p.id}</b><br>2278x1134 · เอียง ${p.tilt}° หันทิศใต้<br>แสงหายจากเงาทั้งปี ${(p.loss * 100).toFixed(1)}%<br>รวม ${p.n} แผง ${p.area} ตร.ม. ~${p.kWp} kWp`; return; }
    if (!measuring && h.object.userData.plate) { const q = h.object.userData.plate; info.innerHTML = `<b>${q.k}</b> · PL${q.s[2]}x${q.s[0]}x${q.s[1]}<br>${q.title}<br>utilization ${q.util}`; return; }
    if (measuring) {
      pts.push(p.clone());
      if (pts.length === 2) {
        if (mline) scene.remove(mline);
        mline = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineBasicMaterial({ color: 0xff3b30, depthTest: false }));
        mline.renderOrder = 9; scene.add(mline);
        const d = pts[0].distanceTo(pts[1]); const dz = Math.abs(pts[0].y - pts[1].y);
        info.textContent = `ระยะ ${d.toFixed(3)} ม. (แนวดิ่ง ${dz.toFixed(3)} ม.)`; pts = [];
      } else info.textContent = 'คลิกจุดที่ 2';
      return;
    }
    const oid = (faceObj[h.object.userData.ci] || [])[h.faceIndex];
    const o = meta.objects[oid];
    if (!o) return;
    const extra = ['clear_w', 'kind', 'riser', 'going', 'h', 'assembly'].filter(k => o[k] !== undefined).map(k => `${k}: ${o[k]}`).join(' · ');
    info.innerHTML = `<b>${o.name}</b><br>ประเภท ${TYPE_TH[o.type] || o.type} · ชั้น ${o.floor || '-'} · ห้อง ${o.room || '-'}<br>` +
      `จุด x ${loc[0].toFixed(2)} y ${loc[1].toFixed(2)} z ${loc[2].toFixed(2)}${extra ? '<br>' + extra : ''}`;
  });
  setView(qs.get('view') || 'p11');
  if (qs.has('plan') && LAB) window.S2K_PLAN(qs.get('plan'));
  if (qs.has('elev')) {
    // orthographic elevation of the office for drawings: front (from the road), back, left, right
    const [cx, cy, zc] = [13.4, 11.6, 6.5], d = 80, e = { front: [0, -1, 38, 15], back: [0, 1, 38, 15], left: [-1, 0, 32, 17], right: [1, 0, 32, 17] }[qs.get('elev')] || [0, -1, 38, 15];
    const W = innerWidth, H = innerHeight, s = Math.max(e[2] / W, 17 / H);
    Object.assign(ocam, { left: -W / 2 * s, right: W / 2 * s, top: H / 2 * s, bottom: -H / 2 * s, near: d - e[3], far: d + e[3], zoom: 1 }); ocam.updateProjectionMatrix();  // near/far clip to the office's own depth: no boundary fence in front, no factory behind
    ocam.up.set(0, 1, 0); ocam.position.copy(T(cx + e[0] * d, cy + e[1] * d, zc)); ocam.lookAt(T(cx, cy, zc)); ELEV = true; ACTIVE = ocam; ctl.enabled = false; LBL.set([]);
  }
  if (qs.has('cam')) { const c = qs.get('cam').split(',').map(Number); cam.position.copy(T(c[0], c[1], c[2])); ctl.target.copy(T(c[3], c[4], c[5])); ctl.update(); }
  if (qs.has('fov')) { cam.fov = +qs.get('fov'); cam.updateProjectionMatrix(); }
  // render mode: warm spots under the pendants near the camera (theme on)
  if (qs.has('render')) await fuReady.then(() => { if (THEME.current !== 'orig') THEME.pendantLights(scene, cam.position, +(qs.get('render') || 12)); });
  if (qs.has('render') && LBL) LBL.set([]);
  if (SHOT) document.querySelectorAll('.panel').forEach(p => p.style.display = 'none');
  if (qs.has('export')) window.S2K_SCENE = scene;            // offline renders (design/tools/render_interior.py)
  window.S2K_READY = true;
});

addEventListener('resize', () => { cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix(); renderer.setSize(innerWidth, innerHeight); });
renderer.setAnimationLoop(() => { if (!ELEV) (ACTIVE === cam ? ctl : octl).update(); renderer.render(scene, ACTIVE); if (LBL) LBL.update(ACTIVE); });
