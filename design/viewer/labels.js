// HTML labels pinned to model points (local x, y, z): rooms in the floor plans, factory machines in 3D / walk mode.
import * as THREE from 'three';
const CSS = `.s2k-lb{position:fixed;left:0;top:0;transform:translate(-50%,-100%);pointer-events:none;white-space:nowrap;font:500 12px/1.25 system-ui,"Noto Sans Thai",sans-serif;
color:#0e182c;background:rgba(255,255,255,.9);border:1px solid #9aa7b8;border-radius:4px;padding:2px 6px;z-index:1;display:none}
.s2k-lb b{display:inline-block;min-width:16px;margin-right:4px;padding:0 4px;border-radius:8px;background:#e5731a;color:#fff;text-align:center;font-weight:600}
.s2k-lb.room{transform:translate(-50%,-50%);background:rgba(255,255,255,.82);border-color:#c5ced9;font-weight:600}
.s2k-lb.room small{display:block;font-weight:400;color:#5a6778;text-align:center}`;
export function labelLayer() {
  if (!document.getElementById('s2k-lb-css')) { const s = document.createElement('style'); s.id = 's2k-lb-css'; s.textContent = CSS; document.head.appendChild(s); }
  let items = []; const v = new THREE.Vector3();
  return {
    set(list) {
      items.forEach(it => it.el.remove());
      items = list.map(it => { const el = document.createElement('div'); el.className = 's2k-lb ' + (it.cls || ''); el.innerHTML = it.html; document.body.appendChild(el);
        return Object.assign({ el, p: new THREE.Vector3(it.x, it.z, -it.y) }, it); });
    },
    update(cam) {
      const W = innerWidth, H = innerHeight;
      for (const it of items) {
        const d = cam.isOrthographicCamera ? 0 : cam.position.distanceTo(it.p);
        v.copy(it.p).project(cam);
        const show = v.z < 1 && v.z > -1 && Math.abs(v.x) < 1.05 && Math.abs(v.y) < 1.05 && d < (it.maxd || 1e9);
        it.el.style.display = show ? 'block' : 'none';
        if (show) it.el.style.left = ((v.x + 1) / 2 * W).toFixed(1) + 'px', it.el.style.top = ((1 - v.y) / 2 * H).toFixed(1) + 'px';
      }
    },
    clear() { this.set([]); },
  };
}
export const machineItems = (d, maxd) => d.machines.map(m => ({ x: m.x, y: m.y, z: m.z + 0.35, html: `<b>${m.no}</b>${m.n}`, maxd }));
