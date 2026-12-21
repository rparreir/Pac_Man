import logging
import sys
import time
from collections.abc import Sequence
from typing import TYPE_CHECKING

from pacman.engine import (
    ConfigError,
    Direction,
    GameEngine,
    GameState,
    GameStatus,
    GhostSnapshot,
    LevelBuildError,
    MazeAdapterError,
    load_config,
    parse_config_args,
)
from pacman.engine.ghosts import GhostMode
from pacman.ui.graphics import Graphics, GraphicsError
from pacman.ui.hud import Hud
from pacman.ui.inputs import (
    cheat_key_converter,
    key_to_direction_converter,
)
from pacman.ui.maze_view import MazeView
from pacman.ui.menu import Menu

if TYPE_CHECKING:
    from pygame import Surface

_CHOMP_CYCLE = (0, 1, 2, 1)


def _interpolated_pixel(
    view: MazeView,
    prev_cell: tuple[int, int],
    curr_cell: tuple[int, int],
    progress: float,
) -> tuple[int, int]:
    """Return interpolated top-left sprite pixel between two cells."""
    px0, py0 = view.cell_to_pixel(*prev_cell)
    px1, py1 = view.cell_to_pixel(*curr_cell)
    draw_x = int(px0 + (px1 - px0) * progress) + view.pad
    draw_y = int(py0 + (py1 - py0) * progress) + view.pad
    return (draw_x, draw_y)


def _pick_player_sprite(
    view: MazeView,
    facing: Direction,
    is_moving: bool,
    frame_count: int,
) -> "Surface":
    """Select Pac-Man sprite keeping last facing direction when stopped."""
    sprites_by_dir = {
        Direction.NORTH: (view.pac_up_1, view.pac_up_2, view.pac_up_3),
        Direction.SOUTH: (view.pac_down_1, view.pac_down_2, view.pac_down_3),
        Direction.WEST: (view.pac_left_1, view.pac_left_2, view.pac_left_3),
        Direction.EAST: (
            view.pac_right_1,
            view.pac_right_2,
            view.pac_right_3,
        ),
    }
    frames = sprites_by_dir[facing]
    if not is_moving:
        return frames[1]
    idx = _CHOMP_CYCLE[(frame_count // 4) % len(_CHOMP_CYCLE)]
    return frames[idx]


def _pick_ghost_sprite(
    view: MazeView,
    ghost: GhostSnapshot,
    frame_count: int,
) -> "Surface":
    """Select the animated ghost sprite matching mode, timer, and ID."""
    if ghost.mode == GhostMode.EATEN:
        return view.eyes

    walk = (frame_count // 8) % 2
    if ghost.mode == GhostMode.EDIBLE:
        if ghost.edible_timer <= 2.0 and int(ghost.edible_timer * 6) % 2 == 0:
            return (view.frightened_white_1, view.frightened_white_2)[walk]
        return (view.frightened_1, view.frightened_2)[walk]

    normal_sets = (
        (view.blinky_1, view.blinky_2),
        (view.pinky_1, view.pinky_2),
        (view.inky_1, view.inky_2),
        (view.clyde_1, view.clyde_2),
    )
    return normal_sets[ghost.ghost_id % 4][walk]


def _draw_cheat_banner(
    gfx: Graphics,
    view: MazeView,
    state: GameState,
) -> None:
    """Display active toggle cheats so reviewers can see enabled flags."""
    active: list[str] = []
    if state.invincible:
        active.append("INVINCIBLE")
    if state.ghosts_frozen:
        active.append("FROZEN")
    if state.speed_boost:
        active.append("2X SPEED")
    if active:
        gfx.put_string(
            view.offset_x,
            gfx.h - 28,
            (247, 233, 75),
            "CHEATS: " + " | ".join(active),
        )


def _draw_level_won_overlay(
    gfx: Graphics,
    state: GameState,
) -> None:
    """Draw a centered overlay banner when a level is cleared."""
    box_w = 520
    box_h = 130
    bx = (gfx.w - box_w) // 2
    by = (gfx.h - box_h) // 2

    gfx.draw_rectangle(gfx.screen, bx, by, box_w, box_h, (18, 10, 31))
    gfx.draw_rectangle(gfx.screen, bx, by, box_w, 4, (138, 63, 240))
    gfx.draw_rectangle(
        gfx.screen, bx, by + box_h - 4, box_w, 4, (138, 63, 240)
    )
    gfx.draw_rectangle(gfx.screen, bx, by, 4, box_h, (138, 63, 240))
    gfx.draw_rectangle(
        gfx.screen, bx + box_w - 4, by, 4, box_h, (138, 63, 240)
    )

    title = f"LEVEL {state.level_number} CLEARED!"
    prompt = f"PRESS SPACE OR ENTER FOR LEVEL {state.level_number + 1}"
    gfx.put_string(
        bx + (box_w - len(title) * 18) // 2,
        by + 28,
        (247, 233, 75),
        title,
        42,
    )
    gfx.put_string(
        bx + (box_w - len(prompt) * 10) // 2,
        by + 84,
        (233, 198, 255),
        prompt,
        24,
    )


def _draw_active_game(
    gfx: Graphics,
    view: MazeView,
    hud: Hud,
    state: GameState,
    frame_count: int,
) -> None:
    """Render maze, HUD, animated sprites, and temporary end-state banners."""
    view.draw(set(state.pacgums), set(state.super_pacgums))
    hud.draw(
        state.score,
        state.lives,
        state.level_number,
        int(state.time_remaining),
    )

    pac_x, pac_y = _interpolated_pixel(
        view,
        state.player_prev_cell,
        state.player_cell,
        state.player_move_progress,
    )
    gfx.put_image(
        _pick_player_sprite(
            view,
            state.player_facing,
            state.player_direction is not None,
            frame_count,
        ),
        pac_x,
        pac_y,
    )

    for ghost in state.ghosts:
        gx, gy = _interpolated_pixel(
            view,
            ghost.prev_cell,
            ghost.cell,
            ghost.move_progress,
        )
        gfx.put_image(
            _pick_ghost_sprite(view, ghost, frame_count),
            gx,
            gy,
        )

    if state.status == GameStatus.LEVEL_WON:
        _draw_level_won_overlay(gfx, state)
    elif state.status == GameStatus.VICTORY:
        gfx.put_string(
            view.offset_x,
            80,
            (255, 220, 0),
            "VICTORY! PRESS ENTER OR ESC FOR MENU",
        )
    elif state.status == GameStatus.GAME_OVER:
        gfx.put_string(
            view.offset_x,
            80,
            (255, 80, 80),
            "GAME OVER! PRESS ENTER OR ESC FOR MENU",
        )


def _run_app(engine: GameEngine, gfx: Graphics) -> None:
    """Run main loop integrating Menu FSM with GameEngine."""
    # TODO(#18): Pass `engine.config` into Menu once Menu accepts `config`.
    menu = Menu(gfx)
    view = MazeView(gfx, engine.layout)
    hud = Hud(gfx, view)
    active_level = engine.get_state().level_number

    frame_count = 0
    last_time = time.monotonic()

    while menu.running:
        now = time.monotonic()
        dt = min(0.05, now - last_time)
        last_time = now
        frame_count += 1

        keys = gfx.key_input()
        if "quit" in keys:
            break

        prev_menu_state = menu.state
        menu.update(keys)

        if prev_menu_state == "MENU" and menu.state == "GAME":
            engine.start_new_game()
            view = MazeView(gfx, engine.layout)
            hud = Hud(gfx, view)
            active_level = engine.get_state().level_number
        elif prev_menu_state != "PAUSE" and menu.state == "PAUSE":
            engine.pause()
        elif prev_menu_state == "PAUSE" and menu.state == "GAME":
            engine.resume()

        if menu.state == "GAME":
            state = engine.get_state()

            if state.status == GameStatus.RUNNING:
                direction = key_to_direction_converter(keys)
                if direction is not None:
                    engine.move(direction)
                cheat_type = cheat_key_converter(keys)
                if cheat_type is not None:
                    engine.cheat(cheat_type)
            elif state.status == GameStatus.LEVEL_WON:
                if "enter" in keys or " " in keys:
                    engine.next_level()

            state = engine.update(dt)

            if state.status == GameStatus.VICTORY:
                menu.score = state.score
                menu.name = ""
                menu.state = "VICTORY"
                menu.draw()
            elif state.status == GameStatus.GAME_OVER:
                menu.score = state.score
                menu.name = ""
                menu.state = "GAME_OVER"
                menu.draw()
            else:
                if state.level_number != active_level:
                    active_level = state.level_number
                    view = MazeView(gfx, engine.layout)
                    hud = Hud(gfx, view)
                _draw_active_game(gfx, view, hud, state, frame_count)
        else:
            menu.draw()

        gfx.next_frame()


def run_cli(argv: Sequence[str]) -> None:
    """Parse CLI config, initialize Engine + UI, and run safely."""
    logging.basicConfig(
        level=logging.INFO,
        format="[%(levelname)s] %(message)s",
    )
    gfx: Graphics | None = None

    try:
        config_path = parse_config_args(argv)
        config = load_config(config_path)
        engine = GameEngine(config)
        gfx = Graphics()
        _run_app(engine, gfx)
    except (
        ConfigError,
        MazeAdapterError,
        LevelBuildError,
        GraphicsError,
    ) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print("Program interrupted.", file=sys.stderr)
        sys.exit(1)
    except Exception as exc:
        print(f"Unexpected error: {exc}", file=sys.stderr)
        sys.exit(1)
    finally:
        if gfx is not None:
            close_fn: object = getattr(gfx, "close", None)
            if callable(close_fn):
                close_fn()
