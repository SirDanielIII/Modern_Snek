"""Build the self-hosted Modern Snek embed with the active Emscripten SDK."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.request import urlopen
from zipfile import ZipFile, ZIP_DEFLATED

WEB = Path(__file__).resolve().parent
ROOT = WEB.parent
DIST = WEB / "dist"
CACHE = WEB / ".cache"
ARCHIVE = ROOT / "releases/v1.1/Modern_Snek-v1.1-web.zip"
PYODIDE = "0.29.2"


def runtime(dest):
    """Bundle a local copy of Pyodide and its matching pygame-ce wheel."""
    dest.mkdir(parents=True)
    cache = CACHE / PYODIDE
    cache.mkdir(exist_ok=True)

    def fetch(name, url=None, sha256=None):
        source = cache / name
        if not source.is_file():
            with urlopen(url or f"https://cdn.jsdelivr.net/pyodide/v{PYODIDE}/full/{name}", timeout=90) as response:
                data = response.read()
            if sha256 and hashlib.sha256(data).hexdigest() != sha256:
                raise ValueError(f"Invalid download of {name}")
            source.write_bytes(data)
        if sha256 and hashlib.sha256(source.read_bytes()).hexdigest() != sha256:
            raise ValueError(f"Invalid cached file {name}")
        shutil.copyfile(source, dest / name)

    for name in ("pyodide-lock.json", "pyodide.mjs", "pyodide.asm.js", "pyodide.asm.wasm", "python_stdlib.zip"):
        fetch(name)
    lock = json.loads((dest / "pyodide-lock.json").read_text(encoding="utf-8"))
    pygame = lock["packages"]["pygame-ce"]
    fetch(pygame["file_name"], sha256=pygame["sha256"])
    for name, path in {
        "Pyodide": f"pyodide/pyodide/{PYODIDE}/LICENSE",
        "Python": "python/cpython/v3.13.2/LICENSE",
        "pygame-ce": "pygame-community/pygame-ce/2.5.6/docs/LGPL.txt",
        "Emscripten": "emscripten-core/emscripten/4.0.9/LICENSE",
    }.items():
        fetch(f"{name}-LICENSE.txt", "https://raw.githubusercontent.com/" + path)


def browser_source(path):
    """Adapt only the temporary game copy. Fail if a menu patch stops matching."""
    code = path.read_text(encoding="utf-8")

    def replace(old, new):
        nonlocal code
        if code.count(old) != 1:
            raise ValueError(f"Expected one occurrence of {old!r} in {path.name}")
        code = code.replace(old, new)

    def omit(start, stop):
        nonlocal code
        first = code.index(start)
        code = code[:first] + code[code.index(stop, first):]

    if path.name == "Modern_Snek.py":
        omit("from modules_MS.m_MS_quit import", "# Surface & Window")
        omit("    elif c.state == 6:", "    elif c.state == 7:")
        replace("while running:", "def frame():\n    global last_time, FPS")
        replace("clock.tick(FPS)", "clock.tick()")
        replace("pg.event.get()", "browser_events()")
        code = "from browser import browser_events\n" + code
    else:
        # requestAnimationFrame handles pacing for every screen.
        code = re.sub(r"(?m)^ +clock\.tick\(.*$", "", code)
    if path.name == "config.py":
        replace("pg.time.set_timer(stopwatch_count, 10)", "# Supplied by browser_events")
    elif path.name == "m_MS_options.py":
        replace("fps_60 = True\nfps_75 = False\nfps_165 = False",
                "fps_60 = False\nfps_75 = False\nfps_165 = True")
        replace("fps_new = 60  # Sets 60 FPS to be the Default", "fps_new = 165")
    elif path.name == "m_MS_main_menu.py":
        omit("    close_game =", "    # Rick Roll Easter Egg")
        omit("    # Quit Game\n", "    screen.blit(header_box")
        replace("100, 750, 300, 100", "100, 750, 650, 100")
        replace("menu_main, 250, 800", "menu_main, 425, 800")
        replace("mm_c_quit = white\n", "")
        replace(", mm_c_quit, change", ", change")
    elif path.name == "m_MS_end.py":
        omit("    quit_game = pg.Rect", "    # Drawing Buttons")
        omit("    pg.draw.rect(end_screen, c.ms_blue, quit_game)", "    # Fonts")
        omit('    m_MS_extra_modules.draw_text("QUIT GAME"', "    # Button Collisions")
        omit("    if quit_game.collidepoint", "    # Blit Screens")
        replace("950, 700, c.square_grid * 5", "950, 700, c.square_grid * 11")
        replace("end_screen, 1075, 750", "end_screen, 1225, 750")
        replace("quit_game_c = white\n", "")
        replace(", quit_game_c\n", "\n")
    code = code.replace("pg.init()", "pg.display.init()")
    compile(code, str(path), "exec")
    return code


def package(tmp, dist):
    game = tmp / "game"
    (game / "modules_MS").mkdir(parents=True)
    for path in [ROOT / "Modern_Snek.py", *sorted((ROOT / "modules_MS").glob("*.py"))]:
        if path.name != "m_MS_quit.py":
            (game / path.relative_to(ROOT)).write_text(browser_source(path), encoding="utf-8", newline="\n")
    shutil.copyfile(WEB / "browser.py", game / "browser.py")
    for path in sorted((ROOT / "resources_MS").rglob("*")):
        if path.suffix.lower() not in (".png", ".ttf", ".mp3"):
            continue
        # Keep music out of the initial download. Web Audio reads MP3s by URL.
        base = dist if path.suffix.lower() == ".mp3" else game
        dest = base / path.relative_to(ROOT)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, dest)
    packager = Path(os.environ["EMSDK"]) / "upstream/emscripten/tools/file_packager.py"
    subprocess.run([os.environ.get("EMSDK_PYTHON", sys.executable), str(packager),
                    "game.data", "--preload", "game@/game", "--js-output=files.js",
                    "--separate-metadata"], cwd=tmp, check=True)
    # Mount the Emscripten package in Pyodide's existing virtual filesystem.
    (tmp / "game.data").rename(dist / "game.data")
    (tmp / "files.js.metadata").rename(dist / "files.json")


def build():
    ARCHIVE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=CACHE) as work:
        tmp = Path(work)
        dist = tmp / "dist"
        runtime(dist / "runtime")
        package(tmp, dist)
        for name in ("index.html", "game.js", "audio.js"):
            shutil.copyfile(WEB / name, dist / name)
        for name in ("main_menu_logo.png", "logo.png"):
            shutil.copyfile(ROOT / "resources_MS" / name, dist / name)
        with ZipFile(tmp / ARCHIVE.name, "w", compression=ZIP_DEFLATED, compresslevel=9) as archive:
            for path in sorted(dist.rglob("*")):
                if path.is_file():
                    archive.write(path, path.relative_to(dist))
        if DIST.exists():
            if DIST.resolve() != DIST or not (DIST / "files.json").is_file():
                raise ValueError(f"Unexpected output directory {DIST}")
            DIST.rename(tmp / "previous")
        dist.rename(DIST)
        (tmp / ARCHIVE.name).replace(ARCHIVE)
    print(DIST, ARCHIVE, sep="\n")


if __name__ == "__main__":
    build()
