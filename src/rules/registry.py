"""One entry point for every implemented action: judge_action(code, kp2d, conf, fps).

Each rules module owns its actions; this registry only routes by action code.
Support is read from each module (SUPPORTED dict, or the keys of CORE_CHECKS).
"""
import importlib

from src.rules import chest_shot, defense, dribble_move, layup, passing, passing_more, steal

# src.rules.__init__ re-exports the function `judge`, shadowing the module name.
_e2e3 = importlib.import_module("src.rules.judge")

_MODULES = (
    (_e2e3, _e2e3.judge),
    (defense, defense.judge_defense),
    (dribble_move, dribble_move.judge),
    (passing, passing.judge_passing),
    (layup, layup.judge_layup),
    (chest_shot, chest_shot.judge_chest_shot),
    (steal, steal.judge_steal),
    (passing_more, passing_more.judge_passing_more),
)


def _codes(module):
    if hasattr(module, "SUPPORTED"):
        return set(module.SUPPORTED)
    return set(module.CORE_CHECKS)


ACTIONS = {code: fn for module, fn in _MODULES for code in _codes(module)}


def supported():
    return sorted(ACTIONS)


def judge_action(action, kp2d, conf, fps, *, extras=None):
    if action not in ACTIONS:
        raise ValueError(f"Unknown action {action!r}. Supported: {', '.join(supported())}")
    return ACTIONS[action](kp2d, conf, fps, action, extras=extras)
