import { mixer } from "./audio.js";

const controls = document.querySelector("#controls");
const loading = document.querySelector("#loading");
const status = document.querySelector("#status");
const canvas = document.querySelector("#canvas");

async function get(path) {
  const response = await fetch(path);
  if (!response.ok) throw new Error("Could not load " + path);
  return response;
}

function failed(error) {
  console.error(error);
  loading.hidden = false;
  const retry = document.createElement("a");
  retry.href = location.href;
  retry.textContent = "Reload game";
  status.replaceChildren("The game couldn't load. ", retry);
}

async function start() {
  const sound = new AudioContext();
  function resumeAudio() {
    if (sound.state === "suspended") sound.resume().catch(console.warn);
  }
  document.addEventListener("pointerdown", resumeAudio, true);
  document.addEventListener("keydown", resumeAudio, true);
  const indexURL = new URL("./runtime/", import.meta.url).href;
  const [py, metadata, bytes] = await Promise.all([
    import("./runtime/pyodide.mjs").then(m => m.loadPyodide({indexURL})),
    get("files.json").then(r => r.json()),
    get("game.data").then(r => r.arrayBuffer())
  ]);
  if (bytes.byteLength !== metadata.remote_package_size) throw new Error("Incomplete game data");
  status.textContent = "Starting game…";
  await py.loadPackage("pygame-ce");
  py.canvas.setCanvas2D(canvas);
  py.registerJsModule("web_mixer", mixer(sound));
  const fs = py.FS;
  for (const {filename, start, end} of metadata.files) {
    fs.mkdirTree(filename.slice(0, filename.lastIndexOf("/")));
    fs.writeFile(filename, new Uint8Array(bytes, start, end - start));
  }
  fs.chdir("/game");
  py.runPython("import sys\nsys.path.insert(0, '/game')\nfrom browser import start, frame, point, key\nstart()");
  const frame = py.globals.get("frame");
  const point = py.globals.get("point");
  const key = py.globals.get("key");

  function pointer(event) {
    if (!event.isPrimary || event.button > 0) return;
    const rect = controls.getBoundingClientRect();
    const down = event.type === "pointerdown";
    if (down) {
      controls.focus({preventScroll: true});
      controls.setPointerCapture(event.pointerId);
    }
    point((event.clientX - rect.left) * 1600 / rect.width,
          (event.clientY - rect.top) * 900 / rect.height,
          down ? 1 : event.type === "pointermove" ? 0 : 2);
  }
  for (const type of ["pointermove", "pointerdown", "pointerup", "pointercancel"]) {
    controls.addEventListener(type, pointer);
  }
  controls.addEventListener("keydown", event => {
    if (event.altKey || event.metaKey || event.ctrlKey) return;
    const name = event.key.toLowerCase();
    if (!["arrowup","arrowdown","arrowleft","arrowright","w","a","s","d","escape"].includes(name)) return;
    event.preventDefault();
    if (!event.repeat) key(name);
  });
  loading.hidden = true;
  let due = 0;
  function animate(now) {
    try {
      if (now >= due) {
        const fps = frame();
        const interval = 1000 / fps;
        due = Math.max(due + interval, now);
      }
      requestAnimationFrame(animate);
    } catch (error) {
      sound.close();
      failed(error);
    }
  }
  requestAnimationFrame(animate);
}

start().catch(failed);
