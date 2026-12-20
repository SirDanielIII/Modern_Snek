# Modern Snek

I made this *Google Snake* clone in Python and Pygame for my Grade 11 Computer Science class (ICS3U1). The [first commit](https://github.com/SirDanielIII/Modern_Snek/commit/57d19646c83de6da849590c218a552bfafebc520) dates back to **December 7, 2020**.

I gave the snek a top hat. It took me another six years to [stop it from smacking into itself on quick turns](https://github.com/SirDanielIII/Modern_Snek/issues/1).

<p align="center">
  <img src="docs/title-screen.png" width="680" alt="Modern Snek desktop title screen with a green snake in a top hat beside the Play Game, Options, How to Play, Credits and Quit Game buttons">
</p>

**[Download the Python game](https://github.com/SirDanielIII/Modern_Snek/releases/download/v1.1/Modern_Snek-v1.1.zip)** · **[Download the web build](https://github.com/SirDanielIII/Modern_Snek/releases/download/v1.1/Modern_Snek-v1.1-web.zip)** · [v1.1 release notes](https://github.com/SirDanielIII/Modern_Snek/releases/tag/v1.1)

## How to play

Click **Play Game**, pick an edition and a grid size, then click **Start Game**. Press **D** to head straight for the first fruit. Each fruit adds one point and makes the snek one square longer. Hit a wall, run into yourself or let the fruit timer run out and it's game over.

Use the mouse for menus. You can switch from WASD to **Arrow Key Controls** in **Options**.

| Action | Default | Arrow keys |
| --- | --- | --- |
| Turn up | W | ↑ |
| Turn down | S | ↓ |
| Turn left | A | ← |
| Turn right | D | → |
| Pause | Esc | Esc |
| Resume | Click **Resume** | Click **Resume** |

You can queue two turns. While heading right, tap **W** then **A** to go up one square and turn left. If you change your mind before the first turn starts, press **S** to go down instead.

### Editions and grid sizes

**Base**, **Daniel**, **Soviet** and **COVID** editions each have their own graphics and music. I recorded the sound effects for Daniel Edition. Try clicking the snek on the title screen if you're feeling brave.

| Cell size | Board | Time per fruit |
| --- | --- | --- |
| 50 px (default) | 24 × 16 | 20 seconds |
| 80 px | 15 × 10 | 10 seconds |
| 25 px | 48 × 32 | 30 seconds |
| 5 px (Absolute Shrimp) | 240 × 160 | 50 seconds |

By default, the snek speeds up every five fruits until you reach 40 points. In **Options**, you can turn off **Gradual Speed Increase**, **Fruit Timer** or both. You can also set the FPS cap, show the FPS counter and adjust music and sound effects separately.

[See the original screenshots from 2021](https://github.com/SirDanielIII/Modern_Snek/blob/21f6c25e9576be340f906f91da0e358a5718463e/README.md)

## Embed the game on a website

Extract [Modern_Snek-v1.1-web.zip](https://github.com/SirDanielIII/Modern_Snek/releases/download/v1.1/Modern_Snek-v1.1-web.zip) into `/games/modern-snek/` on your site. Keep `index.html`, `runtime/` and `resources_MS/` together with the other files. The ZIP includes the WebAssembly runtime, so visitors can play without installing Python.

```html
<iframe
  title="Modern Snek v1.1"
  src="/games/modern-snek/"
  loading="lazy"
  allow="autoplay"
  style="display:block;width:100%;aspect-ratio:16/9;border:0">
</iframe>
```

Click inside the game to focus the keyboard and enable sound. The 1600 × 900 game scales to fit the iframe. The web version defaults to a 165 FPS cap and leaves out both **Quit Game** buttons. You can return to **Main Menu** from the pause or game-over screen.

### Build and preview

To rebuild the embed, extract [the source from `main`](https://github.com/SirDanielIII/Modern_Snek/archive/refs/heads/main.zip). The `web/` build scripts were added after the v1.1 tag. Use Python 3.10 or newer and an activated Emscripten SDK with `EMSDK` set. Run these commands from the project root.

```sh
python web/build.py
python -m http.server 8733 --bind 127.0.0.1 --directory web
```

Open the [iframe preview](http://127.0.0.1:8733/preview.html) or [standalone game](http://127.0.0.1:8733/dist/). The builder packages the game with Pyodide and pygame-ce and produces both `web/dist/` and `releases/v1.1/Modern_Snek-v1.1-web.zip`. See the [web hosting guide](web/README.md) for server settings and build details.

## Run the Python game (v1.1)

1. Extract [Modern_Snek-v1.1.zip](https://github.com/SirDanielIII/Modern_Snek/releases/download/v1.1/Modern_Snek-v1.1.zip) or use a checkout of `main`.
2. Install Python 3.13. Open a terminal in the folder containing `Modern_Snek.py`, `modules_MS/` and `resources_MS/`.
3. Install Pygame and start the game.

```sh
python -m pip install -r requirements.txt
python Modern_Snek.py
```

The desktop game opens in a 1600 × 900 window and defaults to 60 FPS. If you're looking for the original Windows installer, it's on the [v1.03 release page](https://github.com/SirDanielIII/Modern_Snek/releases/tag/1.03).
