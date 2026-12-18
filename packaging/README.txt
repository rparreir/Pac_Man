PAC-MAN
=======

A Pac-Man game written in Python with pygame, made as a 42 school
project.


REQUIREMENTS
------------
Linux, 64-bit, with glibc 2.35 or newer (Ubuntu 22.04 or later).
Nothing else to install: Python and every library are included.


HOW TO RUN
----------
    ./run.sh

Always start the game with run.sh, not with ./pac-man directly.
run.sh first moves into this folder, so the game finds config.json
and the highscores file wherever you launch it from.


CONTROLS
--------
    Arrows / WASD    move (also moves through the menus)
    Enter            select
    P                pause / resume
    Esc              back to the main menu (quits from the main menu)


CHEATS (for testing)
--------------------
    1    invincibility (on / off)
    2    skip level
    3    freeze ghosts (on / off)
    4    extra life
    5    speed boost (on / off)
    6    edible ghosts


CONFIGURATION
-------------
The game reads config.json, in this folder. Edit it with any text
editor.

- Comments are allowed: # ..., // ... and /* ... */
- A missing key uses its default value.
- A value out of range is clamped to the nearest limit.
- Both cases print a warning in the terminal.
- Unknown keys are ignored, without a warning.
- Invalid JSON stops the game with an error message.

    key                       default            limits
    lives                     3                  1 - 99
    pacgum                    42                 1 - 2400
    points_per_pacgum         10                 1 - 10000
    points_per_super_pacgum   50                 1 - 10000
    points_per_ghost          200                1 - 10000
    seed                      42                 1 - 2147483647
    level_max_time            90                 10 - 3600
    highscore_filename        "highscores.json"
    level                     10 levels of 21 x 15

- pacgum: maximum number of pacgums in each level.
- seed: makes the mazes repeatable. The same seed always gives the same
  first level.
- level_max_time: seconds to clear a level.
- level: a list of {"width": W, "height": H}, one per level.
  - width goes from 14 to 60, height from 10 to 40.
  - There are at least 10 levels. A shorter list is completed by
    repeating its last level.


HIGHSCORES
----------
The top 10 scores are saved in highscores.json (or in the file named by
highscore_filename), in this folder. Delete that file to reset the
table.
