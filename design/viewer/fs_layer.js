// Feng shui layout layer for walk mode: option rooms, walls, doors, stairs drawn as simple boxes over the real model.
// Data: model/fengshui.json (design/fengshui/fs_data.py). The DAE is never changed: this is a separate layer, see-through, no collision.
import * as THREE from 'three';
const L2T = (x, y, z) => new THREE.Vector3(x, z, -y);
const ZF = { 1: 0.60, 2: 3.70 };
const KC = { exec: 0xf2c14e, mgr: 0xf7dc8f, office: 0x9fc3ee, meet: 0xc3aef0, wc: 0x7fd0e0, food: 0xf6a878, svc: 0xc9c5ba, hall: 0xf4ecdc, yard: 0xd0d0c8 };
const GREEN = 0x1d8a4a, RED = 0xd0261b;
const CSS = `.fsl{position:fixed;left:0;top:0;transform:translate(-50%,-50%);white-space:nowrap;font:600 12px/1.2 system-ui,"Noto Sans Thai",sans-serif;color:#10223a;
background:rgba(255,255,255,.86);border:1px solid #9aa7b8;border-radius:4px;padding:2px 6px;z-index:1;display:none;pointer-events:none}
.fsl.m{pointer-events:auto;cursor:pointer;background:#ffe600;border:2px solid #111;border-radius:50%;width:26px;height:26px;padding:0;text-align:center;line-height:22px;font:700 13px system-ui}
.fsl.m.bad{background:#d0261b;color:#fff;border-color:#fff}
#fsinfo{position:fixed;left:50%;bottom:calc(46px + env(safe-area-inset-bottom,0px));transform:translateX(-50%);z-index:4;width:min(520px,calc(100vw - 24px));background:rgba(255,255,255,.96);color:#111;
border:1.5px solid #111;border-radius:6px;padding:10px 34px 10px 12px;font:14px/1.5 system-ui,"Noto Sans Thai",sans-serif;display:none}
#fsinfo b{display:block;font-size:15px}#fsinfo i{display:block;font-style:normal;color:#55554f;font-size:12px;margin-top:4px}
#fsinfo button{position:absolute;right:6px;top:6px;background:none;border:0;color:#111;font-size:18px;padding:2px 6px}`;

export function fsLayer(scene, data) {
  if (!document.getElementById('fsl-css')) { const s = document.createElement('style'); s.id = 'fsl-css'; s.textContent = CSS; document.head.appendChild(s); }
  const info = document.createElement('div'); info.id = 'fsinfo'; document.body.appendChild(info);
  const group = new THREE.Group(); scene.add(group);
  let labels = [], picks = [];
  const v = new THREE.Vector3();
  const mat = (c, o) => new THREE.MeshBasicMaterial({ color: c, transparent: o < 1, opacity: o, depthWrite: o >= 1, side: THREE.DoubleSide });
  function box(x0, x1, y0, y1, z0, z1, m, edge) {
    const g = new THREE.BoxGeometry(Math.max(x1 - x0, .02), Math.max(z1 - z0, .02), Math.max(y1 - y0, .02));
    const me = new THREE.Mesh(g, m); me.position.copy(L2T((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)); group.add(me);
    if (edge !== undefined) { const l = new THREE.LineSegments(new THREE.EdgesGeometry(g), new THREE.LineBasicMaterial({ color: edge })); l.position.copy(me.position); group.add(l); }
    return me;
  }
  function seg(a, b, z0, z1, t, m) {     // thin vertical panel along a line
    const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy);
    const g = new THREE.BoxGeometry(L, z1 - z0, t); const me = new THREE.Mesh(g, m);
    me.position.copy(L2T((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (z0 + z1) / 2)); me.rotation.y = Math.atan2(dy, dx); group.add(me); return me;
  }
  function lbl(x, y, z, html, cls, inf) {
    const el = document.createElement('div'); el.className = 'fsl ' + (cls || ''); el.innerHTML = html; document.body.appendChild(el);
    if (inf) el.onclick = (e) => { e.stopPropagation(); show(inf); };
    labels.push({ el, p: L2T(x, y, z), maxd: cls ? 60 : 22 });
  }
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  function show(inf) { info.innerHTML = `<button aria-label="ปิด">×</button><b>${esc(inf.t)}</b>${esc(inf.d || '')}${inf.p ? `<i>หลัก: ${esc(inf.p)}</i>` : ''}`; info.style.display = 'block'; info.querySelector('button').onclick = () => info.style.display = 'none'; }
  function stairBoxes(r, up, z0, z1, m) {      // stepped boxes in a rectangle; up = direction the stair rises ('-y', '+x', ...)
    const ax = up[1], sg = up[0] === '+' ? 1 : -1, n = 9;
    const [a0, a1] = ax === 'x' ? [r[0], r[1]] : [r[2], r[3]];
    for (let i = 0; i < n; i++) {
      const t0 = i / n, t1 = (i + 1) / n, zz = z0 + (z1 - z0) * (i + 1) / n;
      const s0 = sg > 0 ? a0 + (a1 - a0) * t0 : a1 - (a1 - a0) * t1, s1 = sg > 0 ? a0 + (a1 - a0) * t1 : a1 - (a1 - a0) * t0;
      if (ax === 'x') box(s0, s1, r[2], r[3], zz - .06, zz, m); else box(r[0], r[1], s0, s1, zz - .06, zz, m);
    }
  }
  function set(key) {
    group.clear(); labels.forEach(l => l.el.remove()); labels = []; picks = []; info.style.display = 'none';
    const o = data && data[key]; if (!o) return;
    const isO = key === 'O';
    for (const r of o.rooms) {
      const z = ZF[r.fl], [x0, x1, y0, y1] = r.r;
      if (!isO && r.k !== 'hall' && r.k !== 'yard') { const p = box(x0 + .05, x1 - .05, y0 + .05, y1 - .05, z + .02, z + .05, mat(KC[r.k] || 0xcccccc, .45)); p.userData.inf = { t: r.n || 'ห้อง', d: r.why || '' }; picks.push(p); }
      if (r.st !== 'same' && !isO) {
        const m = mat(GREEN, .16);
        for (const [a, b] of [[[x0, y0], [x1, y0]], [[x1, y0], [x1, y1]], [[x1, y1], [x0, y1]], [[x0, y1], [x0, y0]]]) seg(a, b, z, z + 2.6, .04, m).userData.inf = { t: r.n, d: r.why || '' };
        box(x0, x1, y0, y1, z, z + 2.6, mat(GREEN, 0), GREEN);
      }
      if (r.n && !isO && r.k !== 'hall' && r.st !== 'same') lbl((x0 + x1) / 2, (y0 + y1) / 2, z + 1.3, esc(r.n));
    }
    for (const it of o.items) {
      if (it.st === 'same') continue;
      const z = ZF[it.fl], inf = { t: it.n, d: '' };
      const G = mat(GREEN, .55);
      if (it.t === 'glass') seg(it.a, it.b, z, z + 2.9, .03, mat(0x9fd3ff, .22));
      else if (it.t === 'door2' || it.t === 'door1') {
        const [a, b] = [it.a, it.b], h = 2.7, m = mat(GREEN, .9);
        const ax = Math.abs(a[0] - b[0]) > Math.abs(a[1] - b[1]);
        const post = (p) => ax ? box(p[0] - .04, p[0] + .04, p[1] - .06, p[1] + .06, z, z + h, m) : box(p[0] - .06, p[0] + .06, p[1] - .04, p[1] + .04, z, z + h, m);
        post(a); post(b); seg(a, b, z + h - .08, z + h, .12, m); seg(a, b, z, z + h - .08, .02, mat(GREEN, .15)).userData.inf = inf; picks.push(group.children[group.children.length - 1]);
        if (!it.lite) lbl((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z + h + .35, esc(it.n));
      } else if (it.t === 'louvre') {
        const [a, b] = [it.a, it.b], L = Math.hypot(b[0] - a[0], b[1] - a[1]), m = mat(0x55606e, .85);
        for (let s = .15; s < L; s += .3) { const x = a[0] + (b[0] - a[0]) * s / L, y = a[1] + (b[1] - a[1]) * s / L; if (it.gap && x > it.gap[0] && x < it.gap[1]) continue;
          const me = seg([x - .1, y - .1], [x + .1, y + .1], z, z + 2.7, .02, m); me.userData.inf = inf; picks.push(me); }
      } else if (it.t === 'screen' || it.t === 'planter') { const r = it.r; const me = box(r[0], r[1], r[2], r[3], z, z + (it.h || .6), G, GREEN); me.userData.inf = inf; picks.push(me); }
      else if (it.t === 'stair') { stairBoxes(it.r, it.up, z, z + 3.1 * ((it.r[1] - it.r[0]) * (it.r[3] - it.r[2]) > 5 ? 1 : .5), mat(0x6f8fb8, .8)); }
      else if (it.t === 'landing') box(it.r[0], it.r[1], it.r[2], it.r[3], z + 1.5, z + 1.55, mat(0x6f8fb8, .8));
      else if (it.t === 'stairU') { const r = it.r, m = mat(0x6f8fb8, .85), ym = (r[2] + r[3]) / 2, xl = r[0] + 1.3;
        stairBoxes([xl, r[1], ym, r[3]], '-x', z, z + 1.55, m); box(r[0], xl, r[2], r[3], z + 1.5, z + 1.55, m);
        for (let i = 0; i < 9; i++) { const x0 = xl + (r[1] - xl) * i / 9, zz = z + 1.55 + 1.55 * (i + 1) / 9; box(x0, x0 + (r[1] - xl) / 9, r[2], ym, zz - .06, zz, m); } }
      else if (it.t === 'spiral') { const g = new THREE.CylinderGeometry(it.r1, it.r1, 3.55, 32, 1, true); const me = new THREE.Mesh(g, mat(0x6f8fb8, .35)); me.position.copy(L2T(it.c[0], it.c[1], .15 + 1.78)); group.add(me);
        for (let i = 0; i < 18; i++) { const a = i * .55, zz = .15 + 3.55 * (i + 1) / 18; const st = box(-.6, .6, -.14, .14, 0, .05, mat(0x6f8fb8, .9)); st.position.copy(L2T(it.c[0] + Math.cos(a) * .65, it.c[1] + Math.sin(a) * .65, zz)); st.rotation.y = -a; } }
      else if (it.t === 'pond') { const r = it.r; const me = box(r[0], r[1], r[2], r[3], .02, .12, mat(0x3f9ad8, .75), 0x1d5f99); me.userData.inf = inf; picks.push(me); }
      else if (it.t === 'fan') { const [cx, cy] = it.c, R = it.d / 2, zz = it.z, m = mat(0x2a2f38, .9);
        for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3, me = box(0, R, -.09, .09, 0, .03, m); me.geometry.translate(R / 2, 0, 0); me.position.copy(L2T(cx, cy, zz)); me.rotation.y = a; }
        const ring = new THREE.Mesh(new THREE.RingGeometry(R - .05, R, 48), mat(GREEN, .7)); ring.rotation.x = -Math.PI / 2; ring.position.copy(L2T(cx, cy, zz - .02)); group.add(ring);
        box(cx - .03, cx + .03, cy - .03, cy + .03, zz, 7.0, m); lbl(cx, cy, zz - .4, esc(it.n)); }
      else continue;
    }
    for (const it of o.removed) {         // removed: red see-through boxes
      const z = ZF[it.fl] ?? .6, m = mat(RED, it.c ? .16 : .32), inf = { t: 'ตัดออก: ' + it.n, d: '' };
      let me;
      if (it.r) me = box(it.r[0], it.r[1], it.r[2], it.r[3], z, z + (it.t === 'stair' ? 3.1 : 2.6), m, RED);
      else if (it.c) { me = new THREE.Mesh(new THREE.CylinderGeometry(it.r1, it.r1, 3.55, 32, 1, true), m); me.position.copy(L2T(it.c[0], it.c[1] - 1.0, 1.9)); group.add(me); }
      else if (it.a) me = seg(it.a, it.b, z, z + 2.4, .2, m);
      if (me) { me.userData.inf = inf; picks.push(me); }
    }
    for (const d of o.desks) {           // facing arrows for single desks (executives, managers, procurement)
      if (d.cl) continue; const z = ZF[d.fl] + 0.8, dir = { N: [1, 0], S: [-1, 0], E: [0, -1], W: [0, 1] }[d.f]; if (!dir) continue;
      const sh = new THREE.Shape(); sh.moveTo(0, .32); sh.lineTo(.2, 0); sh.lineTo(.07, 0); sh.lineTo(.07, -.3); sh.lineTo(-.07, -.3); sh.lineTo(-.07, 0); sh.lineTo(-.2, 0); sh.closePath();
      const me = new THREE.Mesh(new THREE.ShapeGeometry(sh), mat(GREEN, .95)); me.rotation.x = -Math.PI / 2; me.rotation.z = Math.atan2(-dir[0], dir[1]);
      me.position.copy(L2T(d.x, d.y, z)); group.add(me);
    }
    for (const mk of o.marks) lbl(mk.x, mk.y, ZF[mk.fl] + (mk.fl === 1 ? 2.2 : 2.0), String(mk.n), isO ? 'm bad' : 'm', { t: mk.t, d: mk.d, p: mk.p });
  }
  return {
    set,
    update(cam) { const W = innerWidth, H = innerHeight;
      for (const it of labels) { const d = cam.position.distanceTo(it.p); v.copy(it.p).project(cam);
        const ok = v.z < 1 && v.z > -1 && Math.abs(v.x) < 1.02 && Math.abs(v.y) < 1.02 && d < it.maxd;
        it.el.style.display = ok ? 'block' : 'none'; if (ok) { it.el.style.left = ((v.x + 1) / 2 * W).toFixed(1) + 'px'; it.el.style.top = ((1 - v.y) / 2 * H).toFixed(1) + 'px'; } } },
    pick(ray) { const h = ray.intersectObjects(picks, false); if (h.length && h[0].object.userData.inf) { show(h[0].object.userData.inf); return true; } return false; },
  };
}
