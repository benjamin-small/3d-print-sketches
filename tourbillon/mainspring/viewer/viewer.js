import { drive } from "./drive.js";
import * as T from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import data from "./motion.json";
import cad from "./meshes.json";

const bench = cad.bench;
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
for (const g of rotors.slice(5)) g.position.x = bench.x;
const mechanism = drive(scene, parts, bench);
by("views").insertAdjacentHTML(
  "beforeend",
  '<button id="drive">Motor</button><button id="spring">Balance</button>',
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
  lift = id === "explode" ? 27 : 0;
  const detail = id === "detail";
  const lever = parts.PalletFork;
  {
    for (const key of [
      "Balance",
      "Spring",
      "Hub1",
      "Hub3",
      "Anchor1",
      "Anchor3",
    ])
      parts[key].visible = !detail;
  }
  lever.material.transparent = detail;
  lever.material.opacity = detail ? 0.36 : 1;
  lever.material.depthWrite = !detail;
  lever.material.needsUpdate = true;
  {
    const [target, pos, zoom] = {
      overview: [[35, -55, 18], [365, -240, 510], 0.64],
      top: [[42, -57, 0], [0, 0, 500], 0.55],
      detail: [[0, 54, 30], [0, -78, 460], 2.44],
      spring: [[0, 90, 47], [70, -155, 440], 1.9],
      drive: [[68, -185, 16], [85, -185, 425], 1.26],
      explode: [[42, -57, 57], [425, -135, 205], 0.56],
    }[id];
    cam.up.set(
      ...(["overview", "explode"].includes(id) ? [0, 0, 1] : [0, 1, 0]),
    );
    controls.target.set(...target);
    cam.position.copy(controls.target).add(new T.Vector3(...pos));
    cam.zoom = zoom;
  }
  cam.updateProjectionMatrix();
  by("hint").textContent = detail
    ? "Rim hidden · Fork shown translucent"
    : id === "drive"
      ? "Inner hub turns · Outer tab fixed"
      : id === "explode"
        ? "Separated for inspection · Cord hidden"
        : "Drag to orbit · Scroll to zoom";
  controls.update();
}
for (let b of document.querySelectorAll("#views button"))
  b.onclick = () => view(b.id);
view("overview");
const setPlay = (v) => {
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
  setPlay(false);
};
const dur = data.angles.length / data.fps;
by("scrub").max = dur - 1 / data.fps;
by("next").onclick = () => {
  setPlay(false);
  const next = data.hits.find(([at]) => at > t + 0.005) ?? data.hits[0];
  t = Math.ceil((next[0] + 0.05) * data.fps) / data.fps;
};
const points = data.angles.map(
  (a, i) => (i * 500) / (data.angles.length - 1) + "," + (38 - a[2] * 2.45),
);
by("line").setAttribute("points", points.join(" "));
function draw(now) {
  if (playing)
    t = (t + Math.max(0, Math.min(0.12, (now - last) / 1000)) * speed) % dur;
  last = now;
  const i = Math.floor(t * data.fps),
    a = data.angles[i],
    b = data.angles[Math.min(i + 1, data.angles.length - 1)];
  a.slice(0, 3).forEach((v, j) => {
    const angle = v + (b[j] - v) * (t * data.fps - i);
    rotors[j + 1].rotation.z = (angle * Math.PI) / 180;
    rotors[j + 1].position.z = (j + 1) * lift;
    by("deg" + j).textContent = angle.toFixed(1) + "°";
  });
  const wind = a[3] + (b[3] - a[3]) * (t * data.fps - i);
  rotors[4].position.z = 4 * lift;
  rotors[6].rotation.z = (-wind * Math.PI) / 180;
  rotors[6].position.z = lift;
  rotors[7].position.z = 2 * lift;
  by("drop").textContent = wind.toFixed(1) + "°";
  by("torque").textContent =
    mechanism(
      rotors[1].rotation.z,
      rotors[3].rotation.z,
      wind,
      lift || current === "detail",
    ).toFixed(2) + " mN·m";
  const hit = data.hits.findLast(([at]) => t >= at);
  by("contact").textContent = hit
    ? (hit[2] === 1 ? "Right" : "Left") +
      " pallet  ·  Pin " +
      String(hit[1]).padStart(2, "0")
    : "Released from rest";
  if (t > data.hits.at(-1)[0] + 1)
    by("contact").textContent =
      "Stopped after " + data.hits.length + " catches";
  for (const name of ["Entry", "Exit"]) parts[name].material.emissive.setHex(0);
  if (hit && t - hit[0] < 0.15)
    parts[hit[2] === 1 ? "Entry" : "Exit"].material.emissive.setHex(0xe74b03);
  by("clock").textContent = t.toFixed(2) + " / " + dur + " s";
  by("scrub").value = t;
  by("cursor").setAttribute(
    "transform",
    "translate(" + (t * 500) / dur + " 0)",
  );
  renderer.render(scene, cam);
  requestAnimationFrame(draw);
}
requestAnimationFrame(draw);
