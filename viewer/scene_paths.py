"""Resolve MuJoCo MJCF for CSV preview."""

from __future__ import annotations

from pathlib import Path

TOOLS_ROOT = Path(__file__).resolve().parents[1]
ASSET_ROOT = TOOLS_ROOT / "assets"

SOMA_G1_SCENE = ASSET_ROOT / "unitree_g1" / "scene_29dof.xml"

SCENE_XML_DICT: dict[str, Path] = {
    "unitree_g1": SOMA_G1_SCENE,
}


def resolve_scene_xml(robot_type: str, user_path: str | None = None) -> Path:
    if user_path:
        path = Path(user_path).expanduser().resolve()
        if not path.is_file():
            raise FileNotFoundError(f"Scene XML not found: {path}")
        return path
    if robot_type in SCENE_XML_DICT and SCENE_XML_DICT[robot_type].is_file():
        return SCENE_XML_DICT[robot_type].resolve()
    raise KeyError(
        f"Unknown robot_type: {robot_type}. "
        f"Available: {list(SCENE_XML_DICT)}. Or pass --scene-xml."
    )
