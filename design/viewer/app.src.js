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
const cam = new THREE.PerspectiveCamera(45, innerWidth / innerHeight, 0.1, 2000);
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
    scene.add(m); (groups[ch.ty] || (groups[ch.ty] = [])).push(m);
  });
  status.remove();
  return { meta, faceObj, groups };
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
  for (const ty of Object.keys(TYPE_TH)) {
    if (!groups[ty]) continue;
    const b = document.createElement('button'); b.textContent = TYPE_TH[ty]; b.className = hidden.has(ty) ? '' : 'on';
    const apply = () => groups[ty].forEach(m => m.visible = !hidden.has(ty));
    b.onclick = () => { hidden.has(ty) ? hidden.delete(ty) : hidden.add(ty); b.className = hidden.has(ty) ? '' : 'on'; apply(); };
    apply(); lbox.appendChild(b);
  }
  // level cut
  const cut = ui('cut'), cutv = ui('cutv');
  const setCut = (h) => { clip.constant = h >= 9.9 ? 1000 : h; cutv.textContent = h >= 9.9 ? 'ไม่ตัด' : `+${(+h).toFixed(2)}`; };
  cut.oninput = () => setCut(+cut.value);
  ui('cut1').onclick = () => { cut.value = 2.6; setCut(2.6); };
  ui('cut2').onclick = () => { cut.value = 5.6; setCut(5.6); };
  if (qs.has('cut')) { cut.value = qs.get('cut'); setCut(+qs.get('cut')); }
  // pick + measure
  const info = ui('info'); const ray = new THREE.Raycaster(); const ndc = new THREE.Vector2();
  let measuring = false, pts = [], mline = null;
  ui('measure').onclick = (e) => { measuring = !measuring; e.target.className = measuring ? 'on' : ''; pts = []; if (mline) scene.remove(mline); info.textContent = measuring ? 'คลิกจุดที่ 1' : ''; };
  let down = null;
  renderer.domElement.addEventListener('pointerdown', e => down = [e.clientX, e.clientY]);
  renderer.domElement.addEventListener('pointerup', e => {
    if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 5) return;
    ndc.set(e.clientX / innerWidth * 2 - 1, -e.clientY / innerHeight * 2 + 1); ray.setFromCamera(ndc, cam);
    const hits = ray.intersectObjects(scene.children.filter(o => o.isMesh && o.visible)).filter(h => h.point.y <= clip.constant + 1e-3);
    if (!hits.length) return;
    const h = hits[0]; const p = h.point; const loc = [p.x, -p.z, p.y];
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
  if (SHOT) document.querySelectorAll('.panel').forEach(p => p.style.display = 'none');
  window.S2K_READY = true;
});

addEventListener('resize', () => { cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix(); renderer.setSize(innerWidth, innerHeight); });
renderer.setAnimationLoop(() => { ctl.update(); renderer.render(scene, cam); });
