import { drive } from "./drive.js";
import * as T from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import data from "./motion.json";
import cad from "./meshes.json";

const bench = cad.bench;
const flat = new Float32Array(
  Uint8Array.from(atob(data.trace), (x) => x.charCodeAt(0)).buffer,
);
data.angles = Array.from({ length: flat.length / 5 }, (_, i) =>
  flat.subarray(i * 5 + 1, i * 5 + 5),
);
const by = (id) => document.getElementById(id),
  area = by("area"),
  scene = new T.Scene();
const renderer = new T.WebGLRenderer({
  antialias: true,
  alpha: true,
});
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = T.PCFSoftShadowMap;
area.prepend(renderer.domElement);
const cam = new T.OrthographicCamera(-80, 80, 80, -80, 0.1, 1800);
cam.up.set(0, 1, 0);
const controls = new OrbitControls(cam, renderer.domElement);
controls.minZoom = 0.38;
controls.maxZoom = 6;
const rotors = [0, ...cad.axes].map((y) => {
  let o = new T.Group();
  o.position.y = y;
  scene.add(o);
  return o;
});
const orbit = rotors[11];
for (const group of rotors.slice(1, 5)) orbit.add(group);
orbit.position.z = 41;
const parts = {};
for (const obj of cad.meshes) {
  const g = new T.BufferGeometry();
  g.setAttribute("position", new T.Float32BufferAttribute(obj.verts.flat(), 3));
  g.setIndex(obj.faces.flat());
  g.computeVertexNormals();
  const mat = new T.MeshPhongMaterial({
    color: "#" + obj.color,
    flatShading: true,
    specular: obj.name === "Plinth" ? 0x14191d : 0x555555,
    shininess: 42,
    side: T.DoubleSide,
  });
  const m = new T.Mesh(g, mat);
  m.castShadow = true;
  m.receiveShadow = true;
  if (!["Spring", "Mainspring"].includes(obj.name)) {
    const edges = new T.LineSegments(
      new T.EdgesGeometry(g, 35),
      new T.LineBasicMaterial({
        color: 0x0c1722,
        transparent: true,
        opacity: 0.32,
      }),
    );
    m.add(edges);
  }
  rotors[obj.rotor].add(m);
  parts[obj.name] = m;
}

const mechanism = drive(scene, parts, bench);
by("views").insertAdjacentHTML(
  "beforeend",
  '<button id="cage">Cage</button><button id="planet">Sun</button><button id="drive">Motor</button><button id="spring">Clutch</button>',
);
scene.add(new T.HemisphereLight(0xf2f8ff, 0xffebd7, 1.65));
const light = new T.DirectionalLight(0xfff4de, 2.3);
light.position.set(-90, 120, 260);
light.castShadow = true;
Object.assign(light.shadow.camera, {
  left: -220,
  right: 320,
  top: 220,
  bottom: -340,
  near: 1,
  far: 650,
});
light.shadow.mapSize.set(2048, 2048);
light.shadow.normalBias = 0.024;
light.shadow.bias = -0.00042;
scene.add(light);
const fill = new T.DirectionalLight(0xc6e8ff, 1.24);
fill.position.set(60, -15, 35);
scene.add(fill);
let current = "overview";
let playing = true,
  t = 0,
  speed = 1,
  last = performance.now(),
  lift = 0;
function resize() {
  const w = area.clientWidth,
    h = area.clientHeight,
    r = w / h;
  renderer.setSize(w, h);
  cam.top = Math.max(155, 162 / r);
  cam.bottom = -cam.top;
  cam.right = cam.top * r;
  cam.left = -cam.right;
  cam.updateProjectionMatrix();
}
new ResizeObserver(resize).observe(area);
resize();
function view(id) {
  for (let b of document.querySelectorAll("#views button"))
    b.classList.toggle("on", b.id === id);
  current = id;
  for (const key of ["Mainspring", "WindingHub", "LiftRing", "Winder"]) {
    const mat = parts[key].material;
    mat.transparent = id === "spring";
    mat.opacity = mat.transparent ? 0.18 : 1;
    mat.depthWrite = !mat.transparent;
    mat.needsUpdate = true;
  }
  parts.DrivePin.material.color.setHex(id === "spring" ? 0xd84319 : 0xd7ebed);
  lift = id === "explode" ? 27 : 0;
  const detail = id === "detail";
  const lever = parts.PalletFork;
  const cut = id === "planet";
  for (const key of [
    "Carrier",
    "Crown",
    "CrownBolt0",
    "CrownBolt1",
    "EscapeWheel",
    "Boss",
    "Spring",
    "PalletFork",
    "Impulse",
    "Exit",
    "Entry",
    "Shaft2",
    "Shaft3",
    "Thrust2",
    "Thrust3",
    "Keeper2",
    "Keeper3",
    "Bearing20",
    "Bearing21",
    "Bearing30",
    "Bearing31",
    ...Array.from({ length: 15 }, (_, j) => "Pin" + String(j).padStart(2, "0")),
  ]) {
    parts[key].visible = !cut;
  }
  parts.Planet.material.emissive.setHex(cut ? 0x813600 : 0);
  {
    for (const key of [
      "Balance",
      "Spring",
      "Hub1",
      "Hub3",
      "Anchor1",
      "Anchor3",
    ])
      parts[key].visible = !detail && !cut;
  }
  lever.material.transparent = detail;
  lever.material.opacity = detail ? 0.36 : 1;
  lever.material.depthWrite = !detail;
  lever.material.needsUpdate = true;
  {
    const [target, pos, zoom] = {
      overview: [[0, -90, 42], [405, -214, 535], 0.56],
      top: [[0, -93, 0], [0, 0, 500], 0.53],
      detail: [[0, 0, 68], [0, -55, 460], 1.5],
      cage: [[0, 0, 68], [150, -245, 450], 1.04],
      planet: [[0, 0, 23], [0, -145, 450], 1.38],
      spring: [[0, -216, 58], [160, -180, 106], 2.35],
      drive: [[0, -216, 44], [85, -185, 425], 1.12],
      explode: [[0, -90, 92], [425, -135, 205], 0.54],
    }[id];
    cam.up.set(
      ...(["overview", "explode"].includes(id) ? [0, 0, 1] : [0, 1, 0]),
    );
    controls.target.set(...target);
    cam.position.copy(controls.target).add(new T.Vector3(...pos));
    cam.zoom = zoom;
  }
  cam.updateProjectionMatrix();
  by("hint").textContent = cut
    ? "Cutaway · The pinion orbits the fixed sun"
    : id === "cage"
      ? "The gold tab tracks the escape wheel axle"
      : id === "spring"
        ? "Pin highlighted · Hub transparent"
        : detail
          ? "Rim hidden · Fork shown translucent"
          : id === "drive"
            ? "Inner hub turns · Outer tab fixed"
            : id === "explode"
              ? "Parts separated for inspection"
              : "Drag to orbit · Scroll to zoom";
  controls.update();
}
for (let b of document.querySelectorAll("#views button"))
  b.onclick = () => view(b.id);
view("overview");
const setPlay = (v) => {
  if (v && t >= dur + pre - 1 / data.fps) t = 0;
  playing = v;
  by("play").textContent = playing ? "Pause" : "Play";
};
by("play").onclick = () => setPlay(!playing);
by("speed").onchange = (e) => (speed = Number(e.target.value));
by("scrub").oninput = (e) => {
  setPlay(false);
  t = Number(e.target.value);
};
by("reset").onclick = () => {
  t = 0;
  setPlay(true);
};

const pre = 6,
  dur = data.angles.length / data.fps;
by("scrub").max = dur + pre - 1 / data.fps;
by("hour").onclick = () => {
  t = 3600 + pre;
  speed = 1;
  by("speed").value = "1";
  setPlay(true);
};
by("end").onclick = () => {
  t = dur + pre - 15;
  speed = 1;
  by("speed").value = "1";
  setPlay(true);
};
by("next").onclick = () => {
  setPlay(false);
  const next = data.hits.find(([at]) => at > t - pre + 0.005) ?? data.hits[0];
  t = pre + next[0] + 0.05;
};
const clamp = (u) => Math.max(0, Math.min(u, 1));
function clock(q) {
  return [Math.floor(q / 3600), Math.floor(q / 60) % 60, Math.floor(q % 60)]
    .map((n, i) => (i ? String(n).padStart(2, "0") : n))
    .join(":");
}
function draw(now) {
  if (playing) {
    t +=
      Math.max(0, Math.min(0.12, (now - last) / 1000)) * (t < pre ? 1 : speed);
    if (t >= dur + pre) {
      t = dur + pre - 1 / data.fps;
      setPlay(false);
    }
  }
  last = now;
  const q = Math.max(0, t - pre);
  const i = Math.min(data.angles.length - 1, Math.floor(q * data.fps)),
    a = data.angles[i],
    b = data.angles[Math.min(i + 1, data.angles.length - 1)];
  a.slice(0, 3).forEach((v, j) => {
    const angle = v + (b[j] - v) * (q * data.fps - i);
    rotors[j + 1].rotation.z = (angle * Math.PI) / 180;
    rotors[j + 1].position.z = (j + 1) * lift;
    by("deg" + j).textContent =
      j === 0 ? (angle % 360).toFixed(1) + "°" : angle.toFixed(1) + "°";
  });
  const angle =
    flat[5 * i] +
    (flat[5 * Math.min(i + 1, data.angles.length - 1)] - flat[5 * i]) *
      (q * data.fps - i);
  orbit.rotation.z = (angle * Math.PI) / 180;
  orbit.position.z = 41 + lift;
  parts.Crown.position.z =
    parts.CrownBolt0.position.z =
    parts.CrownBolt1.position.z =
      4 * lift;
  by("turns").textContent = (angle / 360).toFixed(2) + " rev";
  const hand = clamp((t - 1) / 4);
  const wind =
    t < pre
      ? 320 * hand * hand * (3 - 2 * hand)
      : a[3] + (b[3] - a[3]) * (q * data.fps - i);
  const travel = t < pre ? 0 : ((320 - wind) * Math.PI) / 180;
  const pull = 14 * Math.min(clamp(t / 0.85), clamp((6 - t) / 0.85));
  rotors[4].position.z = 4 * lift;
  rotors[5].rotation.z = -10.5 * travel;
  rotors[6].rotation.z = travel;
  rotors[7].rotation.z = rotors[10].rotation.z = (-wind * Math.PI) / 180;
  rotors[5].position.z = lift;
  rotors[6].position.z = 2 * lift;
  rotors[7].position.z = rotors[8].position.z = 3 * lift;
  rotors[10].position.z = 5 * lift + pull;
  by("pin").textContent = pull > 9 ? "Free" : pull > 0 ? "Sliding" : "Engaged";
  by("drop").textContent = wind.toFixed(1) + "°";
  by("torque").textContent =
    mechanism(rotors[3].rotation.z, wind).toFixed(2) + " mN·m";
  const hit = data.hits.findLast(([at]) => q >= at);
  by("contact").textContent =
    t < pre
      ? t < 1
        ? "Lift the drive pin"
        : t < 5
          ? "Wind clockwise"
          : "Seat the pin"
      : hit
        ? (hit[2] === 1 ? "Right" : "Left") +
          " pallet  ·  Pin " +
          String(hit[1]).padStart(2, "0")
        : "Released from rest";
  if (q > data.hits.at(-1)[0] + 1)
    by("contact").textContent =
      "Stopped after " + data.hits.length + " catches";
  for (const name of ["Entry", "Exit"]) parts[name].material.emissive.setHex(0);
  if (hit && q - hit[0] < 0.15)
    parts[hit[2] === 1 ? "Entry" : "Exit"].material.emissive.setHex(0xe74b03);
  by("clock").textContent = t < pre ? "Winding" : clock(q) + " / " + clock(dur);
  by("scrub").value = t;
  const start = Math.min(Math.max(i - 125, 0), data.angles.length - 250);
  by("line").setAttribute(
    "points",
    data.angles
      .slice(start, start + 250)
      .map((u, k) => k * 2 + "," + (38 - u[2] * 2.45))
      .join(" "),
  );
  by("cursor").setAttribute(
    "transform",
    "translate(" + (i - start) * 2 + " 0)",
  );
  renderer.render(scene, cam);
  requestAnimationFrame(draw);
}
requestAnimationFrame(draw);
