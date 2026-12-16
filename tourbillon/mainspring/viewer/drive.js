import * as T from "three";
const rad = Math.PI / 180;
export function drive(scene, parts, spec) {
  const { r, reel, x, y, anchor, frames, section, mode } = spec;
  const spring = parts.Spring.geometry.getAttribute("position"),
    rest = spring.array.slice();
  const main = parts.Mainspring.geometry.getAttribute("position"),
    solid = main.array.slice();
  const line = new T.BufferGeometry();
  const xyz = new T.BufferAttribute(new Float32Array(3 * 260), 3);
  line.setAttribute("position", xyz);
  const cord = new T.Line(line, new T.LineBasicMaterial({ color: 0xff8721 }));
  cord.frustumCulled = false;
  scene.add(cord);
  const reference = frames[0];
  // Rotate each cross-section of the printed strip around its solved center.
  return (angle, theta, wind, hidden) => {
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
    const lo = Math.floor(wind / 5),
      f = wind / 5 - lo;
    const sample = frames[lo].map((a, k) =>
      a.map((v, j) => v + (frames[lo + 1][k][j] - v) * f),
    );
    for (let i = 0; i < section.length; i++) {
      const k = section[i],
        p = sample[k],
        u = solid[i * 3] - reference[k][0],
        v = solid[i * 3 + 1] - reference[k][1];
      main.setXYZ(
        i,
        p[0] + p[2] * u - p[3] * v,
        p[1] + p[3] * u + p[2] * v,
        solid[i * 3 + 2] + p[4],
      );
    }
    main.needsUpdate = true;
    cord.visible = !hidden;
    let j = 0;
    // Two turns less the wheel's absolute rotation, peeling at the left tangent.
    for (let i = 0; i <= 180; i++) {
      const a = Math.PI + (angle - 4 * Math.PI) * (1 - i / 180);
      xyz.setXYZ(
        j++,
        r * Math.cos(a),
        r * Math.sin(a),
        9.5 + (a - Math.PI) * 0.08,
      );
    }
    for (let i = 0; i <= 72; i++) {
      const a = Math.PI + (((anchor - wind) * rad - Math.PI) * i) / 72;
      xyz.setXYZ(j++, x + reel * Math.cos(a), y + reel * Math.sin(a), 9.5);
    }
    line.setDrawRange(0, j);
    xyz.needsUpdate = true;
    const idx = Math.floor(wind / 2),
      table = spec.table;
    return (
      table[idx][1] + (table[idx + 1][1] - table[idx][1]) * (wind / 2 - idx)
    );
  };
}
