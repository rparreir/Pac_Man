# Project analysis and decisions

## What the subject asks for

We read the subject and split it into four needs:

1. **Rules:** player, ghosts, points, lives, levels and time.
2. **Screens:** menu, game, pause, end screens and highscores.
3. **Data:** a config file that can be wrong and highscores that must last.
4. **Delivery:** a maze package from another group and a build on Itch.io.

The two biggest risks were a crash in the defense and two people changing the
same code. Most decisions below come from that.

## Decisions

| Decision | Why |
|---|---|
| Engine and interface are separate | We could work at the same time, and the rules can be tested without opening a window |
| The engine gives the interface a read-only picture of the game each frame | The interface can draw everything but cannot change the rules by mistake |
| `pygame`, only with functions that exist in the MLX | The subject requires it. All of it is in `graphics.py`, with a table of the equivalents |
| One adapter for the maze package (`maze.py`) | We use the package as it is. If it changes, we only change one file |
| Bad config values are fixed and logged | The game keeps running and the terminal says what was wrong |
| Characters move from cell to cell | Walls and collisions stay simple, and the drawing fills the space between cells |
| Each ghost has its own behaviour | The game is less predictable (see below) |
| Highscores in a JSON file, top 10 only | Easy to read and to reset. A damaged file never stops the game |
| When the time runs out, the player loses a life | The level goes on and the pacgums already eaten stay eaten |
| 240 seconds per level | A good route takes about 180 seconds in the biggest maze, so 120 was not enough |
| `uv` for the dependencies | Both of us have the same versions with one command |
| PyInstaller for the package | The player does not need to install Python |

## The ghosts

They choose the next cell by the distance to a target, without calculating the
full path.

| Ghost | Behaviour |
|---|---|
| Blinky | Goes to the player's cell |
| Pinky | Aims 3 cells ahead of the player |
| Inky | 40% of the time moves at random, otherwise chases |
| Clyde | Chases from far and goes back to its corner when he is close |