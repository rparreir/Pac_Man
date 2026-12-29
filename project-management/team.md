# Team

## Who did what

We split the game in two parts that could be built separately: the engine
knows the rules and never draws, and the interface draws and never decides
the rules.

| | lmuler-f - engine | rparreir - interface |
|---|---|---|
| **Code** | `pacman/engine/`, `pacman/app.py` | `pacman/ui/`, `pacman/highscores.py`, packaging |
| **Work** | Config parser, maze adapter, levels, player, ghosts, game rules, cheat mode, first integration | Repository setup, graphics layer, maze drawing, HUD, menus, sprites, end screens, highscores, Itch.io build, full integration |

The acceptance tests, the README and the defense belong to both of us.

## How we decided

- We wrote the issues together with a "done" criterion before starting to code.
- Each of us was free to decide inside their own part.
- Anything that touched both parts was discussed in the pull request.
- We talked on discord daily until the end of the projected.

## How we handled issues

Pull requests were where we caught most problems. 19 of the 20 were merged by
the other teammate, and 13 have a written review.

| Problem | Found by | What we did |
|---|---|---|
| One ghost started in the wrong corner on tall mazes (PR #30) | Ruben, with a small maze viewer | Lennon fixed it and added a test for the four corners |
| Lint error and a missing function call in the graphics layer (PR #26) | Lennon, in the review | Ruben fixed both before the merge |
| Missing docstrings in the game rules (PR #37) | Ruben, in the review | Lennon added them |
| The menu always read `config.json`, even with another file (PR #39) | Lennon, in the review | Left for the integration and fixed in #18 |

## Blocking points

- **Slow start:** the window stayed black for about 4 seconds while the
  backgrounds were painted pixel by pixel. We now paint a small strip and copy
  it down the screen, and the start takes less than 1 second (#43).
- **Wrong first screen:** the menu was merged opening on the Game Over screen.
  It was fixed in the first integration (PR #45).
- **Integration came late:** the game could only be played from start to end
  when both parts were ready, on 21 December.