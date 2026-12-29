# Risks

| Risk | Chance | Impact | What we did about it | What happened |
|---|---|---|---|---|
| The game crashes in the defense | Medium | High | Every error has a clear message, and we tested broken files on purpose | No crash in the final tests |
| Engine and interface do not fit together | Medium | High | The engine only gives the interface a read-only picture of the game, and an issue was reserved for a first integration (#17) | It fitted, but the integration came late (21 December) and needed small fixes |
| The config is changed in the defense | High | Medium | Wrong values are replaced by safe ones, and any file name works | The menu ignored other file names. Fixed in #18 |
| The maze package fails or gives a bad maze | Low | High | Only `maze.py` talks to the package, and it checks the maze before using it | It never failed. We also tested it reinstalled |
| The package does not work on Itch.io | Medium | High | We made a test build (#9) before the final one | The test build worked. The final one is in #20 |
| Drawing is too slow | High | Medium | Backgrounds are painted once and then only copied | The start took about 4 seconds. Fixed in #43 |
| The last levels are too hard to finish | Medium | Medium | The time is in the config, and there are cheats to test every level | 120 seconds was not enough for the last levels. It is now 240 |
| We run out of time | Medium | High | Each issue has a priority, and the basic parts came first | The menus finished later than planned, but nothing was cut |
| One of us cannot explain the other's code | Medium | High | We review each other's pull requests and explain our part before the defense (#23) | Still to do |
