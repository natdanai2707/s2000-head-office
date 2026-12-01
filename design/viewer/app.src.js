// S-2000 Head Office 3D viewer (orbit, level cut, layers, measure, metadata). Source of model/app.js (esbuild).
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';

const V = window.S2K_VERSION || 'dev';
const qs = new URLSearchParams(location.search);
const SHOT = qs.has('shot');
const T = (x, y, z) => new THREE.Vector3(x, z, -y);           // local (x along road, y to factory, z up) -> three

const TYPE_TH = {
  site: 'พื้นที่', tree: 'ต้นไม้', fence: 'รั้ว', factory: 'โรงงานเดิม', parking: 'ที่จอด', slab: 'พื้น', wall: 'ผนัง', glass: 'กระจก', window: 'หน้าต่าง', door: 'ประตู',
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
scene.add(new THREE.HemisphereLight(0xeef4ff, 0xa09a90, 2.0));
scene.add(new THREE.AmbientLight(0xffffff, 0.6));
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
  const [geo, bin, meta] = await Promise.all([
    fetch(`geo.json?v=${V}`).then(r => r.json()),
    fetch(`geo.bin?v=${V}`).then(r => r.arrayBuffer()),
    fetch(`objects.json?v=${V}`).then(r => r.json()),
  ]);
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
  const STEEL_OBJ = new Set(OLDF.hide), NARROW = new Set(OLDF.narrow_only);
  // roof sheet + old purlins in one object: wide triangles are sheet (shortest altitude > 0.6 m), narrow strips are purlins
  const wideTri = (pa, t) => { const k = t * 9, P = (i) => new THREE.Vector3(pa[k + i * 3], pa[k + i * 3 + 1], pa[k + i * 3 + 2]);
    const a = P(0), b = P(1), c = P(2), ar = b.clone().sub(a).cross(c.clone().sub(a)).length();
    const L = Math.max(a.distanceTo(b), b.distanceTo(c), c.distanceTo(a)); return ar / L > 0.6; };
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
      const pa = g.attributes.position.array; let cut = null;
      for (let t = 0; t < ch.c / 3; t++) { const oid = faceObj[ci][t]; if (oid != null && (STEEL_OBJ.has(oid) || (NARROW.has(oid) && !wideTri(pa, t)))) { if (!cut) cut = pa.slice(); for (let k = t * 9; k < t * 9 + 9; k++) cut[k] = 0; } }
      if (cut) m.userData.posCut = { full: g.attributes.position, cut: new THREE.BufferAttribute(cut, 3) };
    }
    scene.add(m); (groups[ch.ty] || (groups[ch.ty] = [])).push(m);
  });
  status.remove();
  return { meta, faceObj, groups };
}


// ---------------- Phase 3 steel BIM layer (model/steel.json from structure/tools/web_export.py)
const STEEL_RGB = [108 / 255, 140 / 255, 174 / 255];
const utilColor = (u) => u == null ? 0x9ca3af : u < 0.5 ? 0x16a34a : u < 0.75 ? 0xeab308 : u <= 0.9 ? 0xf97316 : 0xdc2626;
function profileShape(p) {
  const k = 0.001, H = p.H * k, B = p.B * k, tw = p.tw * k, tf = p.tf * k, sh = new THREE.Shape();
  const poly = (pts) => { sh.moveTo(pts[0][0], pts[0][1]); pts.slice(1).forEach(q => sh.lineTo(q[0], q[1])); sh.closePath(); };
  if (p.shape === 'H') poly([[-B / 2, -H / 2], [B / 2, -H / 2], [B / 2, -H / 2 + tf], [tw / 2, -H / 2 + tf], [tw / 2, H / 2 - tf], [B / 2, H / 2 - tf], [B / 2, H / 2], [-B / 2, H / 2], [-B / 2, H / 2 - tf], [-tw / 2, H / 2 - tf], [-tw / 2, -H / 2 + tf], [-B / 2, -H / 2 + tf]]);
  else if (p.shape === 'RHS') { poly([[-B / 2, -H / 2], [B / 2, -H / 2], [B / 2, H / 2], [-B / 2, H / 2]]); const h = new THREE.Path(); h.moveTo(-B / 2 + tw, -H / 2 + tw); h.lineTo(-B / 2 + tw, H / 2 - tw); h.lineTo(B / 2 - tw, H / 2 - tw); h.lineTo(B / 2 - tw, -H / 2 + tw); h.closePath(); sh.holes.push(h); }
  else if (p.shape === 'PIPE') { sh.absarc(0, 0, H / 2, 0, Math.PI * 2, false); const h = new THREE.Path(); h.absarc(0, 0, H / 2 - tw, 0, Math.PI * 2, true); sh.holes.push(h); }
  else if (p.shape === 'C') { const C = p.C * k; poly([[0, -H / 2], [B, -H / 2], [B, -H / 2 + C], [B - tw, -H / 2 + C], [B - tw, -H / 2 + tw], [tw, -H / 2 + tw], [tw, H / 2 - tw], [B - tw, H / 2 - tw], [B - tw, H / 2 - C], [B, H / 2 - C], [B, H / 2], [0, H / 2]]); }
  else if (p.shape === 'L') poly([[0, 0], [B, 0], [B, tw], [tw, tw], [tw, H], [0, H]]);
  else poly([[-B / 2, -H / 2], [B / 2, -H / 2], [B / 2, H / 2], [-B / 2, H / 2]]);
  return sh;
}
let STEEL = null;
async function loadSteel() {
  if (STEEL) return STEEL;
  const d = await fetch(`steel.json?v=${V}`).then(r => r.json());
  const root = new THREE.Group(); root.visible = false; scene.add(root);
  // polygonOffset: BIM steel sits a hair behind the architecture where they touch (joist tops = floor top +3.59) so the floor never flickers
  const OFS = { polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 4 };
  const mats = new Map(); const base = new THREE.MeshStandardMaterial({ color: new THREE.Color().setRGB(...STEEL_RGB, THREE.SRGBColorSpace), roughness: 0.5, metalness: 0.3, clippingPlanes: [clip], side: THREE.DoubleSide, ...OFS });
  const meshes = [];
  const shapes = {}; for (const [k, p] of Object.entries(d.profiles)) shapes[k] = profileShape(p);
  for (const m of d.members) {
    if (m.mesh) {
      const pos = new Float32Array(m.mesh.length);
      for (let i = 0; i < m.mesh.length; i += 3) { pos[i] = m.mesh[i]; pos[i + 1] = m.mesh[i + 2]; pos[i + 2] = -m.mesh[i + 1]; }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.computeVertexNormals();
      const me = new THREE.Mesh(g, base); me.userData.steel = m; me.castShadow = true; root.add(me); meshes.push(me); continue;
    }
    for (const pc of m.pc) {
      const a = new THREE.Vector3(...pc.a), b = new THREE.Vector3(...pc.b), L = a.distanceTo(b); if (L < 1e-3) continue;
      const dz = b.clone().sub(a).normalize(), w = new THREE.Vector3(...pc.w), xr = w.clone().cross(dz).normalize();
      const g = new THREE.ExtrudeGeometry(shapes[m.prof], { depth: L, bevelEnabled: false, curveSegments: 10 });
      const me = new THREE.Mesh(g, base);
      const mtx = new THREE.Matrix4().makeBasis(T(xr.x, xr.y, xr.z), T(w.x, w.y, w.z), T(dz.x, dz.y, dz.z)); mtx.setPosition(T(a.x, a.y, a.z));
      me.applyMatrix4(mtx); me.userData.steel = Object.assign({ part: pc.part, asm: pc.asm, cut: pc.cut }, m); me.castShadow = true; root.add(me); meshes.push(me);
    }
  }
  const pmat = new THREE.MeshStandardMaterial({ color: 0x8aa0b8, roughness: 0.5, metalness: 0.3, clippingPlanes: [clip], ...OFS });
  for (const p of d.plates) {
    const g = new THREE.BoxGeometry(p.s[0] / 1000, p.s[1] / 1000, p.s[2] / 1000); const me = new THREE.Mesh(g, pmat);
    const u = new THREE.Vector3(...p.u), v = new THREE.Vector3(...p.v), n = u.clone().cross(v);
    const mtx = new THREE.Matrix4().makeBasis(T(u.x, u.y, u.z), T(v.x, v.y, v.z), T(n.x, n.y, n.z)); mtx.setPosition(T(...p.c));
    me.applyMatrix4(mtx); me.userData.plate = Object.assign({ title: (d.conn[p.t] || {}).title, util: (d.conn[p.t] || {}).util }, p); root.add(me); meshes.push(me);
  }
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

load().then(({ meta, faceObj, groups }) => {
  // views
  const vbox = ui('views');
  for (const [k, v] of Object.entries(VIEWS)) {
    const b = document.createElement('button'); b.textContent = v.th; b.onclick = () => setView(k); vbox.appendChild(b);
  }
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
  const showSteel = async (on) => {
    const st = await loadSteel(); st.root.visible = on; sb.className = on ? 'on' : ''; ub.style.display = on ? '' : 'none';
    // every face of the architect's steel objects goes, whatever material or group it was sorted into; the existing factory stays
    for (const ty of Object.keys(groups)) groups[ty].forEach(m => {
      if (m.userData.posCut) { m.geometry.setAttribute('position', on ? m.userData.posCut.cut : m.userData.posCut.full); m.geometry.computeBoundingSphere(); }
    });
    if (on) info.innerHTML = `<b>เหล็ก BIM (Phase 3)</b><br>${st.d.members.length} ชิ้น + ${st.d.plates.length} เพลท · ${(st.d.total_kg / 1000).toFixed(1)} ตัน<br>คลิกชิ้นเหล็กดูหน้าตัด ความยาว น้ำหนัก utilization`;
  };
  sb.onclick = () => showSteel(!(STEEL && STEEL.root.visible));
  ub.onclick = () => { STEEL.setUtil(!STEEL.utilMode); ub.className = STEEL.utilMode ? 'on' : '';
    if (STEEL.utilMode) info.innerHTML = 'utilization: <span style="color:#16a34a">■</span> &lt;0.50 <span style="color:#eab308">■</span> 0.50-0.75 <span style="color:#f97316">■</span> 0.75-0.90 <span style="color:#dc2626">■</span> &gt;0.90'; };
  // PV panels (structure/tools/pv_layout.py -> model/pv.json)
  const pvb = document.createElement('button'); pvb.textContent = 'โซลาร์'; lbox.appendChild(pvb); let PV = null;
  const showPV = async (on) => {
    if (!PV) {
      const d = await fetch(`pv.json?v=${V}`).then(r => r.json()); PV = new THREE.Group(); scene.add(PV);
      const mat = new THREE.MeshStandardMaterial({ color: 0x0f2a5c, roughness: 0.25, metalness: 0.4, clippingPlanes: [clip] });
      for (const p of d.panels) {
        const g = new THREE.BoxGeometry(p.x1 - p.x0, d.panel.t, p.y1 - p.y0); const me = new THREE.Mesh(g, mat);
        me.position.copy(T(...p.c)); me.rotation.z = p.tilt * Math.PI / 180; me.castShadow = true; me.userData.pv = Object.assign({ n: d.n, kWp: d.kWp, area: d.area_m2 }, p); PV.add(me);
      }
    }
    PV.visible = on; pvb.className = on ? 'on' : '';
  };
  pvb.onclick = () => showPV(!(PV && PV.visible));
  if (qs.get('pv') !== '0') showPV(true);
  if (qs.get('steel') !== '0') showSteel(true).then(() => { if (qs.get('steel') === 'util') ub.onclick(); });
  // level cut
  const cut = ui('cut'), cutv = ui('cutv');
  const setCut = (h) => { clip.constant = h >= 9.9 ? 1000 : h; cutv.textContent = h >= 9.9 ? 'ไม่ตัด' : `+${(+h).toFixed(2)}`; };
  cut.oninput = () => setCut(+cut.value);
  ui('cut1').onclick = () => { cut.value = 2.6; setCut(2.6); };
  ui('cut2').onclick = () => { cut.value = 5.6; setCut(5.6); };
  if (qs.has('cut')) { cut.value = qs.get('cut'); setCut(+qs.get('cut')); }
  // pick + measure
  const info = ui('info'); info.onclick = () => { info.innerHTML = ''; }; const ray = new THREE.Raycaster(); const ndc = new THREE.Vector2();
  let measuring = false, pts = [], mline = null;
  ui('measure').onclick = (e) => { measuring = !measuring; e.target.className = measuring ? 'on' : ''; pts = []; if (mline) scene.remove(mline); info.textContent = measuring ? 'คลิกจุดที่ 1' : ''; };
  let down = null;
  renderer.domElement.addEventListener('pointerdown', e => down = [e.clientX, e.clientY]);
  renderer.domElement.addEventListener('pointerup', e => {
    if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 5) return;
    ndc.set(e.clientX / innerWidth * 2 - 1, -e.clientY / innerHeight * 2 + 1); ray.setFromCamera(ndc, cam);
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
  if (qs.has('cam')) { const c = qs.get('cam').split(',').map(Number); cam.position.copy(T(c[0], c[1], c[2])); ctl.target.copy(T(c[3], c[4], c[5])); ctl.update(); }
  if (SHOT) document.querySelectorAll('.panel').forEach(p => p.style.display = 'none');
  window.S2K_READY = true;
});

addEventListener('resize', () => { cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix(); renderer.setSize(innerWidth, innerHeight); });
renderer.setAnimationLoop(() => { ctl.update(); renderer.render(scene, cam); });
