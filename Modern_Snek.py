# -----------------------------------------------------------#----------#
# Modern Snek v1.1 Full Release by Sir Daniel III           #----------#
# Coded by Daniel Zhuo | Grade 11 Computer Science (ICS3U1)  #----------#
# -----------------------------------------------------------#----------#
# Features:                                                  #----------#
# 1. Multiple Theme/Game Modes                                 #--------#
# 2. Well Designed User Interface                               #-------#
# 3. Many Customizable Options, Including:                       #------#
#       a) Various Framerate Modes (for your potato PC)            #----#
#       b) Different Game Settings (for the perfect snek game)       #--#
#       c) WASD/Arrow Key Modes (for you weird people using arrow keys) #
#       d) Show FPS (to show how crappy the game is running)         #--#
#       e) Volume Adjustment (so your ears are kept intact)        #----#
# 4. Easter Eggs (snek hat)                                      #------#
# 5. And more! I guess... :D                                   #--------#
# -----------------------------------------------------------#----------#

import os
import sys
import time

# Importing Modules
import pygame as pg
from pygame.math import Vector2

# config starts Pygame timers as soon as it is imported.
pg.init()

from modules_MS import config as c
from modules_MS import m_MS_boot  # Boot Menu
from modules_MS import m_MS_audio_sys as a  # Audio System
from modules_MS import m_MS_extra_modules  # Extra Tools
from modules_MS import m_MS_game  # Game Screen
from modules_MS import m_MS_main_menu  # Main Menu
from modules_MS import m_MS_menu_fades  # Menu Fade Function
from modules_MS import m_MS_options  # Options Menu
from modules_MS.colours import *
from modules_MS.m_MS_HTP import how_to_play  # How to Play
from modules_MS.m_MS_credits import game_credits  # Game Credits
from modules_MS.m_MS_end import end  # End Screen
from modules_MS.m_MS_mode import mode  # Choose Mode
from modules_MS.m_MS_quit import quit_game  # Quit Game

# Surface & Window
surface = pg.display.set_mode((c.width, c.height), flags=pg.HWSURFACE and pg.DOUBLEBUF)  # Main Screen
pg.display.set_caption("Modern Snek")  # Sets Caption Text
snek_img = pg.image.load(os.getcwd() + "/resources_MS/logo.png").convert_alpha()  # Importing Caption Icon
pg.display.set_icon(snek_img)  # Sets Caption Icon

# Clocks
clock = pg.time.Clock()
FPS = 165

# Global VariablesBigNoodleTitling
running = True  # Runs The Game Loop
small_font = pg.font.Font("resources_MS/Big Noodle Titling.ttf", 25)  # FPS Counter Font
last_time = time.perf_counter()  # Used for Delta Time (Framerate Independence)

# ------------------------------------------- Main Program Loop --------------------------------------------------------
while running:
    global trans_alpha
    # ------------------------------------------------------------------------------------------------------------------
    # Framerate Independence
    now = time.perf_counter()
    dt = (now - last_time) * 60
    last_time = now
    # ------------------------------------------------------------------------------------------------------------------
    click = False  # Resets Click Variable
    # ------------------------------------------------------------------------------------------------------------------
    for event in pg.event.get():  # User did something
        if event.type == pg.QUIT:  # If User Clicked Close
            pg.quit()
            sys.exit()
        if event.type == pg.MOUSEBUTTONDOWN:  # When Mouse Button Clicked
            if event.button == 1:  # Left Mouse Button
                click = True
                c.mouse_down = True
        if event.type == pg.MOUSEBUTTONUP:  # Reset Mouse Down value when button is released
            if event.button == 1:  # Left Mouse Button
                c.mouse_down = False
        if c.state == 7 and not c.pause and not c.dead:  # These conditions only work during the game
            if event.type == pg.KEYDOWN:  # Includes WASD/Arrow Key Mods
                # Pause Menu
                if event.key == pg.K_ESCAPE:
                    c.pause = True
                    c.channel3.play(a.m_click)  # Click Sound
                # Snek Movement
                elif event.key == (pg.K_w if c.WASD_e else pg.K_UP):
                    m_MS_game.queue_turn(Vector2(0, -1), a.daniel_up if c.m_daniel_e else a.move_up)
                elif event.key == (pg.K_s if c.WASD_e else pg.K_DOWN):
                    m_MS_game.queue_turn(Vector2(0, 1), a.daniel_down if c.m_daniel_e else a.move_down)
                elif event.key == (pg.K_a if c.WASD_e else pg.K_LEFT):
                    m_MS_game.queue_turn(Vector2(-1, 0), a.daniel_left if c.m_daniel_e else a.move_left)
                elif event.key == (pg.K_d if c.WASD_e else pg.K_RIGHT):
                    m_MS_game.queue_turn(Vector2(1, 0), a.daniel_right if c.m_daniel_e else a.move_right)
            if event.type == c.stopwatch_count:  # Event that happens every 10 milliseconds
                m_MS_game.stopwatch()  # Count Seconds
    # ------------------------------------------------------------------------------------------------------------------
    # Main Function Programs
    if c.state == 0:  # Bootup
        m_MS_boot.boot(surface, clock)
    # ------------------------------------------------------------------------------------------------------------------
    elif c.state == 1:  # Main Menu
        m_MS_main_menu.main_menu(surface, click, clock, FPS, dt)
    # ------------------------------------------------------------------------------------------------------------------
    elif c.state == 2:  # Choose Mode
        mode(surface, click, clock, FPS, dt)
    # ------------------------------------------------------------------------------------------------------------------
    elif c.state == 3:  # Options
        m_MS_options.options(surface, click, clock, FPS, dt)
    # ------------------------------------------------------------------------------------------------------------------
    elif c.state == 4:  # How to Play
        how_to_play(surface, click, clock, FPS, dt)
    # ------------------------------------------------------------------------------------------------------------------
    elif c.state == 5:  # Credits
        game_credits(surface, click, clock, FPS, dt)
    # ------------------------------------------------------------------------------------------------------------------
    elif c.state == 6:  # Quit Game
        quit_game(surface, clock, FPS, dt)
    # ------------------------------------------------------------------------------------------------------------------
    elif c.state == 7:  # Play Game
        m_MS_game.main_snek(surface, click, clock, FPS, dt)
    # ------------------------------------------------------------------------------------------------------------------
    elif c.state == 8:  # End Screen
        end(surface, click, clock, FPS, dt)
    # ------------------------------------------------------------------------------------------------------------------
    if m_MS_menu_fades.trans_alpha != 0:  # Don't render fade surface when not fading (Saves 10FPS)
        surface.blit(m_MS_menu_fades.transition, (0, 0))
    # ------------------------------------------------------------------------------------------------------------------
    m_MS_extra_modules.display_fps(m_MS_options.show_fps, surface, clock, small_font, white)  # Display FPS Function
    # ------------------------------------------------------------------------------------------------------------------
    a.audio_mixer()  # Audio System That Manages All Sound
    # ------------------------------------------------------------------------------------------------------------------
    pg.display.update()  # Update Screen
    # ------------------------------------------------------------------------------------------------------------------
    # Boot Screen Runs 165FPS Default - Switch To User FPS When In Menu
    if c.state != 0:
        FPS = m_MS_options.fps_new
        clock.tick(FPS)
    # ------------------------------------------------------------------------------------------------------------------
    # Debugging Prints
    # print(f"FPS: {int(clock.get_fps())} | State: {c.state} | "
    #       f"Click: {click} | Fade Opacity: {m_MS_menu_fades.trans_alpha}")
