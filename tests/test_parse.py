"""Unit tests for pacman.engine.parse."""

import logging
from pathlib import Path

import pytest

from pacman.engine.constants import (
    DEFAULT_HIGHSCORE_FILENAME,
    DEFAULT_LEVEL_HEIGHT,
    DEFAULT_LEVEL_WIDTH,
    DEFAULT_LIVES,
    MAX_LEVEL_WIDTH,
    MIN_LEVEL_HEIGHT,
    MIN_LEVEL_WIDTH,
    MIN_LEVELS,
    MIN_LIVES,
)
from pacman.engine.parse import (
    ConfigError,
    load_config,
    parse_config_args,
)


def _write_cfg(tmp_path: Path, name: str, content: str) -> Path:
    cfg_file = tmp_path / name
    cfg_file.write_text(content, encoding="utf-8")
    return cfg_file


def test_parse_config_args_valid() -> None:
    assert parse_config_args(["my_cfg.json"]) == Path("my_cfg.json")


@pytest.mark.parametrize(
    "argv",
    [[], ["a.json", "b.json"], ["config.txt"], ["no_ext"]],
)
def test_parse_config_args_invalid(argv: list[str]) -> None:
    with pytest.raises(ConfigError):
        parse_config_args(argv)


def test_load_valid_config_with_comments_and_hash_in_string(
    tmp_path: Path,
) -> None:
    content = """
    # Full line comment
    {
        # Indented comment
        "highscore_filename": "scores#1//test.json", // inline comment
        "lives": 5,
        "pacgum": 50,
        "points_per_pacgum": 15,
        "points_per_super_pacgum": 75,
        "points_per_ghost": 300,
        "seed": 42,
        "level_max_time": 120,
        /* multi-line
           block comment */
        "level": [
            {"width": 20, "height": 14},
            {"width": 25, "height": 18}
        ],
        "unknown_extra_key": {"foo": "bar"}
    }
    """
    cfg_path = _write_cfg(tmp_path, "valid.json", content)
    cfg = load_config(cfg_path)

    assert cfg.highscore_filename == "scores#1//test.json"
    assert cfg.lives == 5
    assert cfg.pacgum == 50
    assert cfg.points_per_pacgum == 15
    assert cfg.points_per_super_pacgum == 75
    assert cfg.points_per_ghost == 300
    assert cfg.seed == 42
    assert cfg.level_max_time == 120
    assert len(cfg.levels) == MIN_LEVELS
    assert cfg.levels[0].width == 20
    assert cfg.levels[0].height == 14
    assert cfg.levels[1].width == 25
    assert cfg.levels[9].width == 25


def test_faulty_values_clamped_and_bool_rejected(
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    content = """
    {
        "highscore_filename": "   ",
        "lives": true,
        "pacgum": -10,
        "seed": 0,
        "level_max_time": 999999,
        "level": [
            {"width": 2, "height": 3},
            {"width": 999, "height": 15},
            "not_a_dict"
        ]
    }
    """
    cfg_path = _write_cfg(tmp_path, "faulty.json", content)
    with caplog.at_level(logging.WARNING):
        cfg = load_config(cfg_path)

    assert cfg.highscore_filename == DEFAULT_HIGHSCORE_FILENAME
    assert cfg.lives == DEFAULT_LIVES
    assert cfg.pacgum == 1
    assert cfg.seed == 1
    assert cfg.level_max_time == 3_600
    assert cfg.levels[0].width == MIN_LEVEL_WIDTH
    assert cfg.levels[0].height == MIN_LEVEL_HEIGHT
    assert cfg.levels[1].width == MAX_LEVEL_WIDTH
    assert cfg.levels[2].width == DEFAULT_LEVEL_WIDTH
    assert cfg.levels[2].height == DEFAULT_LEVEL_HEIGHT
    assert len(cfg.levels) == MIN_LEVELS
    assert len(caplog.records) >= 5


def test_empty_object_falls_back_to_all_defaults(tmp_path: Path) -> None:
    cfg_path = _write_cfg(tmp_path, "empty.json", "{}")
    cfg = load_config(cfg_path)
    assert cfg.lives >= MIN_LIVES
    assert len(cfg.levels) == MIN_LEVELS


def test_fatal_file_and_json_errors(tmp_path: Path) -> None:
    with pytest.raises(ConfigError):
        load_config(tmp_path / "missing.json")

    bad_json = _write_cfg(tmp_path, "bad.json", "{ invalid json }")
    with pytest.raises(ConfigError):
        load_config(bad_json)

    list_root = _write_cfg(tmp_path, "list.json", "[1, 2, 3]")
    with pytest.raises(ConfigError):
        load_config(list_root)

    unclosed_comment = _write_cfg(tmp_path, "unclosed.json", "/* oops {}")
    with pytest.raises(ConfigError):
        load_config(unclosed_comment)
