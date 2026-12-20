# Modern Snek v1.1 web embed

## Put the game on your site

Extract `releases/v1.1/Modern_Snek-v1.1-web.zip` into `/games/modern-snek/` under the site's public directory. You can also copy the contents of `web/dist/` there. The game should open at `/games/modern-snek/index.html`. Keep the subfolders, capitalization and spaces in filenames intact.

Paste this into your page. Change the path in `src` if you chose a different folder.

```html
<iframe
  title="Modern Snek v1.1"
  src="/games/modern-snek/"
  loading="lazy"
  allow="autoplay"
  style="display:block;width:100%;aspect-ratio:16/9;border:0">
</iframe>
```

Serve over HTTPS. Serve `.wasm` as `application/wasm` and `.js` and `.mjs` as JavaScript. Let the host serve the `.data`, `.whl`, `.zip`, `.json` and `.mp3` files directly. Exclude the game folder from any fallback that rewrites file requests to the site's home page.

Click inside the game to focus it and enable audio. Move with WASD, or select the arrow keys in Options. Escape pauses the game. The web version defaults to a 165 FPS cap and follows the browser's refresh rate. The main menu and game-over screen omit Quit. The desktop release retains both Quit buttons and its 60 FPS default.

## Preview locally

From the repository root, run the command below and open [the iframe preview](http://127.0.0.1:8733/preview.html).

```sh
python -m http.server 8733 --bind 127.0.0.1 --directory web
```

## Rebuild

Use Python 3.10 or newer with an activated Emscripten SDK and `EMSDK` set. Run from the project root.

```sh
python web/build.py
```

The builder regenerates `web/dist/` and the web ZIP. It uses emsdk's file packager for the Python files, artwork and font. It bundles a precompiled Pyodide 0.29.2 WebAssembly runtime, pygame-ce and their license files. The first build downloads missing runtime files from jsDelivr and license files from GitHub into `web/.cache/`. The deployed embed runs from your own host. Web Audio loads the original MP3s on demand.

The web adaptations run on temporary copies of the Python sources. If you change the menu layout, update the matching menu edits in `browser_source()` in `web/build.py`.
