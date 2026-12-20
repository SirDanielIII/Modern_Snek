"""Browser events, stopwatch and audio for the packaged game."""
import pygame as pg
import web_mixer
from js import performance

pg.mixer = web_mixer
pg.display.init()
pg.font.init()
pg.time.get_ticks = lambda: int(performance.now())

pointer = (0, 0)
pg.mouse.get_pos = lambda: pointer
pending = []
keys = {"w": pg.K_w, "a": pg.K_a, "s": pg.K_s, "d": pg.K_d,
        "arrowup": pg.K_UP, "arrowleft": pg.K_LEFT, "arrowdown": pg.K_DOWN,
        "arrowright": pg.K_RIGHT, "escape": pg.K_ESCAPE}


def point(x, y, action):
    global pointer
    pointer = int(x), int(y)
    if action:
        kind = pg.MOUSEBUTTONDOWN if action == 1 else pg.MOUSEBUTTONUP
        pending.append(pg.event.Event(kind, button=1, pos=pointer))


def key(name):
    if name in keys:
        pending.append(pg.event.Event(pg.KEYDOWN, key=keys[name]))


def browser_events():
    global pending, last_tick
    # Discard duplicate SDL input. The overlay scales browser coordinates.
    pg.event.clear()
    events, pending = pending, []
    now = performance.now()
    last_tick = max(last_tick, now - 200)
    while now - last_tick >= 10:
        events.append(pg.event.Event(game.c.stopwatch_count))
        last_tick += 10
    return events


def start():
    global game, last_tick
    import Modern_Snek as game
    last_tick = performance.now()


def frame():
    game.frame()
    return game.FPS
