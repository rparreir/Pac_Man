# Acceptance test plan

We went through the subject and tested each rule. Last run: 28 December.

- **Script:** temporary programs that press the keys and check the result.
  They were written with AI help and are not in the repository.
- **By hand:** one of us playing

## Levels

| Test | How | Result |
|---|---|---|
| Level 1 is always the same, level 2 is random | pytest, script | OK |
| 4 super-pacgums and 4 ghosts in the corners, player in the middle | Script, all 10 levels | OK |
| Every pacgum can be eaten | Script, all 10 levels | OK |
| The level time is enough | Script | From 40 to 171 seconds, and the limit is 240 |
| The maze package fails or gives a bad maze | pytest | Clear error message |

## Game rules

| Test | How | Result |
|---|---|---|
| Arrows and WASD move in 4 directions | Script | OK |
| Nobody crosses a wall | pytest, script | OK |
| Points for pacgums, super-pacgums and ghosts come from the config | pytest, script | OK |
| The score never goes down | Script | OK |
| A ghost takes one life and the player goes back to the middle | pytest, script | OK |
| Ghosts chase, run away when edible and come back to their corner | pytest | OK |
| When the time runs out, the player loses a life | pytest | OK |
| Score and lives are kept in the next level | pytest, script | OK |

## Screens

| Test | How | Result |
|---|---|---|
| Menu: start, highscores, instructions and exit | Script | OK |
| Pause stops the game, resume continues it, and we can go back to the menu | pytest, script | OK |
| Losing all lives opens Game Over, and level 10 opens Victory | pytest, script | OK |
| Name: up to 10 characters, letters, digits and spaces only | Script | OK |
| The highscore is still there after closing the game | Script, by hand | OK |
| Broken highscore file | Script | Warning, and the game opens |

## Cheats

| Key | Cheat | Result |
|---|---|---|
| 1 | Invincible | OK |
| 2 | Skip level | OK |
| 3 | Freeze ghosts | OK |
| 4 | Extra life | OK |
| 5 | Double speed | OK |
| 6 | Edible ghosts | OK |

## Install and package

| Test | How | Result |
|---|---|---|
| `make install`, `make run`, `make lint` and `make clean` on a clean copy | Script | OK |
| Maze package reinstalled | Script | OK |
| `make package`, then open the game from another folder | Script | OK |
| Test build downloaded from Itch.io (#9) | By hand | OK |

## Bugs found and fixed

| Bug | Fixed in |
|---|---|
| One ghost started in the wrong corner on tall mazes | PR #30 |
| Some keys did not work when typing the name | #43 |
| The window stayed black for about 4 seconds | #43 |
| The game opened on the Game Over screen | PR #45 |
| The menu ignored the config file given in the command | #18 |
| The active cheats were never shown | #18 |
| The last levels had too little time | #18 |
| The package opened an old demo of the menu | #20 |
| The package had no instructions | #20 |
