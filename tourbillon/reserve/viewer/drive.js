import * as T from "three";

export function drive(scene, parts, spec) {
  const { frames, section, mode } = spec;
  const spring = parts.Spring.geometry.getAttribute("position"),
    rest = spring.array.slice();
  const main = parts.Mainspring.geometry.getAttribute("position"),
    solid = main.array.slice();
  const reference = frames[0];
  // Rotate each cross-section of the printed strip around its solved center.
  return (theta, wind) => {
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
    const idx = Math.floor(wind / 2),
      table = spec.table;
    return (
      table[idx][1] + (table[idx + 1][1] - table[idx][1]) * (wind / 2 - idx)
    );
  };
}
