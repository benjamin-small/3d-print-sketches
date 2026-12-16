import * as T from "three";

// Geometry in this module is only the cord and the illustrative 12 g mass.
// The solid parts, including the flexure, come from the FreeCAD document.
export function drive(scene, parts, spec) {
  const { px, py, pz, guide, r, start, mode } = spec;
  const spring = parts.Spring.geometry.getAttribute("position");
  const rest = spring.array.slice();
  const tint = new T.MeshPhongMaterial({ color: 0xffb34a, shininess: 45 });
  const mass = new T.Mesh(new T.CylinderGeometry(7, 7, 10, 48), tint);
  mass.rotation.x = Math.PI / 2;
  scene.add(mass);
  const spool = new T.Group();
  spool.position.set(px, py, pz);
  scene.add(spool);
  spool.attach(parts.Sheave);
  const tick = new T.Mesh(new T.BoxGeometry(0.6, 1.4, 3.6), tint);
  tick.position.set(4.02, 0, 7.2);
  spool.add(tick);
  const line = new T.BufferGeometry();
  const xyz = new T.BufferAttribute(new Float32Array(3 * 456), 3);
  line.setAttribute("position", xyz);
  const cord = new T.Line(line, new T.LineBasicMaterial({ color: 0xffb62d }));
  cord.frustumCulled = false;
  scene.add(cord);
  return (angle, theta, lift, hidden) => {
    // Small-deflection displacements per radian, with finite hub rotation.
    const s = Math.sin(theta),
      c = Math.cos(theta) - 1;
    for (let i = 0; i < mode.length; i++) {
      const [dx, dy] = mode[i];
      spring.setXY(
        i,
        rest[3 * i] + s * dx + c * dy,
        rest[3 * i + 1] + s * dy - c * dx,
      );
    }
    spring.needsUpdate = true;
    const payout = r * (angle - (start * Math.PI) / 180);
    spool.rotation.x = payout / guide;
    cord.visible = mass.visible = !lift && !hidden;
    mass.position.set(px, py - guide, -27 - payout);
    let j = 0;
    // Seven wraps at the reference mark. The free end peels off toward -Y.
    for (let i = 0; i <= 420; i++) {
      const a = Math.PI + (angle - 14 * Math.PI) * (1 - i / 420);
      xyz.setXYZ(
        j++,
        r * Math.cos(a),
        r * Math.sin(a),
        8 + ((0.5 * i) / 420) * (7 - angle / (2 * Math.PI)),
      );
    }
    for (let i = 0; i <= 32; i++) {
      const a = (i * Math.PI) / 64;
      xyz.setXYZ(j++, px, py - guide * Math.sin(a), pz + guide * Math.cos(a));
    }
    xyz.setXYZ(j++, px, py - guide, mass.position.z);
    line.setDrawRange(0, j);
    xyz.needsUpdate = true;
    return payout;
  };
}
