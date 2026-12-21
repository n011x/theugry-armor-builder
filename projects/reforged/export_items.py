"""Export verified Reforged Blockbench masters (iron, wooden, stone, golden, diamond, netherite, bow) to a 1.21.1 resource pack."""
from __future__ import annotations

import base64
import hashlib
import json
import math
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PACK_DIR = ROOT / "pack"
NAMESPACE = "reforged"
PACK_FORMAT = 34
ALLOWED_ANGLES = (-45.0, -22.5, 0.0, 22.5, 45.0)
MATERIALS = ("iron", "wooden", "stone", "golden", "diamond", "netherite")
TOOL_TYPES = ("sword", "axe", "pickaxe", "shovel", "hoe")
ITEMS = tuple((material, f"{material}_{tool}") for material in MATERIALS for tool in TOOL_TYPES)
BOW_STATES = (
    ("bow_idle", "bow"),
    ("bow_pulling_0", "bow_pulling_0"),
    ("bow_pulling_1", "bow_pulling_1"),
    ("bow_pulling_2", "bow_pulling_2"),
)
BOW_OVERRIDES = [
    {"predicate": {"pulling": 1}, "model": "item/bow_pulling_0"},
    {"predicate": {"pulling": 1, "pull": 0.65}, "model": "item/bow_pulling_1"},
    {"predicate": {"pulling": 1, "pull": 0.9}, "model": "item/bow_pulling_2"},
]


def _round(value: float) -> float | int:
    rounded = round(value, 6)
    if rounded == 0:
        return 0
    if float(rounded).is_integer():
        return int(rounded)
    return rounded


def _shift(point: list[float]) -> list[float | int]:
    shifted = [_round(coord + 8.0) for coord in point]
    assert all(-16.0 <= v <= 32.0 for v in shifted), f"Coordinate out of [-16, 32]: {shifted}"
    return shifted


def _rotate_xyz(point: tuple[float, float, float], rot_deg: tuple[float, float, float]) -> tuple[float, float, float]:
    """Apply Minecraft ItemTransform rotation order: R_x * R_y * R_z."""
    x, y, z = point
    rx, ry, rz = (math.radians(a) for a in rot_deg)
    cz, sz = math.cos(rz), math.sin(rz)
    x, y = x * cz - y * sz, x * sz + y * cz
    cy, sy = math.cos(ry), math.sin(ry)
    x, z = x * cy + z * sy, -x * sy + z * cy
    cx, sx = math.cos(rx), math.sin(rx)
    y, z = y * cx - z * sx, y * sx + z * cx
    return x, y, z


def _fit_display_transform(
    elements: list[dict],
    rotation: tuple[float, float, float],
    target_span: float = 14.0,
) -> dict:
    """Compute scale and translation so the rotated model is centered in a 16x16 slot."""
    xs, ys = [], []
    for elem in elements:
        x0, y0, z0 = (v - 8.0 for v in elem["from"])
        x1, y1, z1 = (v - 8.0 for v in elem["to"])
        for cx in (x0, x1):
            for cy in (y0, y1):
                for cz in (z0, z1):
                    px, py, _ = _rotate_xyz((cx, cy, cz), rotation)
                    xs.append(px)
                    ys.append(py)
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    span = max(max_x - min_x, max_y - min_y)
    scale = round(target_span / span, 4)
    tx = round(-((min_x + max_x) / 2.0) * scale, 2)
    ty = round(-((min_y + max_y) / 2.0) * scale, 2)
    return {
        "rotation": list(rotation),
        "translation": [tx, ty, 0],
        "scale": [scale, scale, scale],
    }


def _build_display(item_id: str, elements: list[dict]) -> dict:
    # Grip is at (8, 8, 8). In MC hand space, +Y is up along the shaft and -Z is forward.
    # Sword/pickaxe/axe/hoe have their working direction along +X -> R_y(+90) maps +X to -Z.
    # Shovel has its concave scoop facing +Z -> R_y(180) maps +Z to -Z.
    if item_id.endswith("_shovel"):
        tp_r_rot = [-10, 180, 0]
        tp_l_rot = [-10, 180, 0]
        fp_r_rot = [15, 180, 0]
        fp_l_rot = [15, 180, 0]
        gui_rot = (15, -20, -45)
        fixed_rot = (0, 0, -45)
    elif item_id.endswith(("_axe", "_hoe")):
        # Flip around Y in GUI/fixed so the cutting edge faces top-left like vanilla icons.
        tp_r_rot = [-10, 90, 0]
        tp_l_rot = [-10, -90, 0]
        fp_r_rot = [15, 90, 0]
        fp_l_rot = [15, -90, 0]
        gui_rot = (15, 160, 45)
        fixed_rot = (0, 180, 45)
    else:
        tp_r_rot = [-10, 90, 0]
        tp_l_rot = [-10, -90, 0]
        fp_r_rot = [15, 90, 0]
        fp_l_rot = [15, -90, 0]
        gui_rot = (15, -20, -45)
        fixed_rot = (0, 0, -45)

    # Metal axes (iron, golden, diamond, netherite) have their haft offset by +0.15 along +X
    # (wooden_axe & stone_axe are centered at X=0); after R_y(+90) that is -0.15 along Z.
    tp_z = 1.15 if item_id in ("iron_axe", "golden_axe", "diamond_axe", "netherite_axe") else 1.0

    return {
        "thirdperson_righthand": {
            "rotation": tp_r_rot,
            "translation": [0, 0.5, tp_z],
            "scale": [0.95, 0.95, 0.95],
        },
        "thirdperson_lefthand": {
            "rotation": tp_l_rot,
            "translation": [0, 0.5, tp_z],
            "scale": [0.95, 0.95, 0.95],
        },
        "firstperson_righthand": {
            "rotation": fp_r_rot,
            "translation": [1.13, 2.5, 1.13],
            "scale": [0.68, 0.68, 0.68],
        },
        "firstperson_lefthand": {
            "rotation": fp_l_rot,
            "translation": [1.13, 2.5, 1.13],
            "scale": [0.68, 0.68, 0.68],
        },
        "ground": {
            "rotation": [0, 0, 0],
            "translation": [0, 3, 0],
            "scale": [0.5, 0.5, 0.5],
        },
        "gui": _fit_display_transform(elements, gui_rot, target_span=14.0),
        "fixed": _fit_display_transform(elements, fixed_rot, target_span=13.5),
    }


def _build_bow_display(all_elements: list[dict]) -> dict:
    # Grip is at (8, 8, 8), +Y up along limbs, -X forward (arrow), +X back (bowstring).
    # R_y(-90) maps -X -> -Z (forward) and +X -> +Z (bowstring toward archer).
    # Left hand negates ry in Minecraft ItemTransform.apply, so ry=+90 yields the same facing.
    # All four draw states share display transforms fitted over their combined bounds so the grip
    # stays steady with zero shift or rescale across idle and pulling_0..2.
    return {
        "thirdperson_righthand": {
            "rotation": [0, -90, 0],
            "translation": [0, 0.5, 1.0],
            "scale": [0.95, 0.95, 0.95],
        },
        "thirdperson_lefthand": {
            "rotation": [0, 90, 0],
            "translation": [0, 0.5, 1.0],
            "scale": [0.95, 0.95, 0.95],
        },
        "firstperson_righthand": {
            "rotation": [20, -90, 0],
            "translation": [1.13, 3.2, 1.13],
            "scale": [0.68, 0.68, 0.68],
        },
        "firstperson_lefthand": {
            "rotation": [20, 90, 0],
            "translation": [1.13, 3.2, 1.13],
            "scale": [0.68, 0.68, 0.68],
        },
        "ground": {
            "rotation": [0, 0, 0],
            "translation": [0, 4, 0],
            "scale": [0.5, 0.5, 0.5],
        },
        "gui": _fit_display_transform(all_elements, (15, -20, -45), target_span=14.0),
        "fixed": _fit_display_transform(all_elements, (0, 0, -45), target_span=13.5),
    }


def _convert_element(cube: dict, uv_scale_x: float, uv_scale_y: float) -> dict:
    assert cube.get("type", "cube") == "cube", f"Unsupported element type: {cube.get('type')}"
    assert not cube.get("inflate"), f"Inflate not supported: {cube['name']}"
    assert not cube.get("box_uv"), f"box_uv not supported: {cube['name']}"
    assert cube.get("visibility", True) and cube.get("export", True), f"Hidden element: {cube['name']}"

    out: dict = {
        "name": cube["name"],
        "from": _shift(cube["from"]),
        "to": _shift(cube["to"]),
    }

    rot = cube.get("rotation")
    if rot and any(rot):
        nonzero = [(axis, angle) for axis, angle in zip(("x", "y", "z"), rot) if angle]
        assert len(nonzero) == 1, f"Multi-axis rotation on {cube['name']}: {rot}"
        axis, angle = nonzero[0]
        assert angle in ALLOWED_ANGLES, f"Disallowed angle on {cube['name']}: {angle}"
        out["rotation"] = {
            "axis": axis,
            "angle": _round(angle),
            "origin": _shift(cube["origin"]),
        }

    faces: dict = {}
    for side, face in cube["faces"].items():
        assert face["texture"] == 0, f"Unexpected texture index on {cube['name']}.{side}: {face['texture']}"
        assert not face.get("rotation"), f"Unexpected face rotation on {cube['name']}.{side}"
        u0, v0, u1, v1 = face["uv"]
        uv = [
            _round(u0 / uv_scale_x),
            _round(v0 / uv_scale_y),
            _round(u1 / uv_scale_x),
            _round(v1 / uv_scale_y),
        ]
        assert all(0.0 <= v <= 16.0 for v in uv), f"UV out of [0, 16] on {cube['name']}.{side}: {uv}"
        faces[side] = {"uv": uv, "texture": "#0"}
    out["faces"] = faces
    return out


def export_item(material: str, item_id: str) -> dict:
    master_dir = ROOT / material / item_id
    bbmodel_path = master_dir / f"{item_id}.bbmodel"
    texture_src = master_dir / "textures" / f"{item_id}.png"

    data = json.loads(bbmodel_path.read_text(encoding="utf-8"))
    res = data["resolution"]
    assert res == {"width": 512, "height": 512}, f"Unexpected resolution in {item_id}: {res}"
    uv_scale_x = res["width"] / 16.0
    uv_scale_y = res["height"] / 16.0

    for group in data.get("groups", []):
        assert group.get("origin", [0, 0, 0]) == [0, 0, 0], f"Non-zero group origin in {item_id}: {group}"
        assert group.get("rotation", [0, 0, 0]) == [0, 0, 0], f"Non-zero group rotation in {item_id}: {group}"

    assert len(data["textures"]) == 1, f"Expected 1 texture in {item_id}"
    embedded = base64.b64decode(data["textures"][0]["source"].split(",", 1)[1])
    png_bytes = texture_src.read_bytes()
    assert hashlib.sha256(embedded).hexdigest() == hashlib.sha256(png_bytes).hexdigest(), (
        f"Embedded PNG differs from {texture_src}"
    )

    elements = [_convert_element(cube, uv_scale_x, uv_scale_y) for cube in data["elements"]]
    atlas_ref = f"{NAMESPACE}:item/{item_id}"
    model = {
        "credit": f"Reforged {material.capitalize()} master export",
        "texture_size": [res["width"], res["height"]],
        "gui_light": "front",
        "textures": {
            "0": atlas_ref,
            "particle": atlas_ref,
        },
        "elements": elements,
        "display": _build_display(item_id, elements),
    }

    model_dst = PACK_DIR / "assets" / "minecraft" / "models" / "item" / f"{item_id}.json"
    texture_dst = PACK_DIR / "assets" / NAMESPACE / "textures" / "item" / f"{item_id}.png"
    model_dst.parent.mkdir(parents=True, exist_ok=True)
    texture_dst.parent.mkdir(parents=True, exist_ok=True)

    model_dst.write_text(json.dumps(model, indent=2) + "\n", encoding="utf-8")
    shutil.copyfile(texture_src, texture_dst)
    return model


def export_bow_states() -> list[tuple[str, dict]]:
    loaded: list[tuple[str, dict, list[dict], Path]] = []
    for master_id, item_id in BOW_STATES:
        master_dir = ROOT / "bow" / master_id
        bbmodel_path = master_dir / f"{master_id}.bbmodel"
        texture_src = master_dir / "textures" / f"{master_id}.png"

        data = json.loads(bbmodel_path.read_text(encoding="utf-8"))
        res = data["resolution"]
        assert res == {"width": 512, "height": 512}, f"Unexpected resolution in {master_id}: {res}"
        uv_scale_x = res["width"] / 16.0
        uv_scale_y = res["height"] / 16.0

        # Bow groups carry non-zero pivots for authoring but must have zero rotation.
        for group in data.get("groups", []):
            assert group.get("rotation", [0, 0, 0]) == [0, 0, 0], f"Non-zero group rotation in {master_id}: {group}"

        assert len(data["textures"]) == 1, f"Expected 1 texture in {master_id}"
        embedded = base64.b64decode(data["textures"][0]["source"].split(",", 1)[1])
        png_bytes = texture_src.read_bytes()
        assert hashlib.sha256(embedded).hexdigest() == hashlib.sha256(png_bytes).hexdigest(), (
            f"Embedded PNG differs from {texture_src}"
        )

        elements = [_convert_element(cube, uv_scale_x, uv_scale_y) for cube in data["elements"]]
        loaded.append((item_id, res, elements, texture_src))

    all_elements = [elem for _, _, elems, _ in loaded for elem in elems]
    bow_display = _build_bow_display(all_elements)

    exported: list[tuple[str, dict]] = []
    for item_id, res, elements, texture_src in loaded:
        atlas_ref = f"{NAMESPACE}:item/{item_id}"
        model: dict = {
            "credit": "Reforged Bow master export",
            "texture_size": [res["width"], res["height"]],
            "gui_light": "front",
            "textures": {
                "0": atlas_ref,
                "particle": atlas_ref,
            },
            "elements": elements,
            "display": bow_display,
        }
        if item_id == "bow":
            model["overrides"] = BOW_OVERRIDES

        model_dst = PACK_DIR / "assets" / "minecraft" / "models" / "item" / f"{item_id}.json"
        texture_dst = PACK_DIR / "assets" / NAMESPACE / "textures" / "item" / f"{item_id}.png"
        model_dst.parent.mkdir(parents=True, exist_ok=True)
        texture_dst.parent.mkdir(parents=True, exist_ok=True)

        model_dst.write_text(json.dumps(model, indent=2) + "\n", encoding="utf-8")
        shutil.copyfile(texture_src, texture_dst)
        exported.append((item_id, model))
    return exported


def write_pack_mcmeta() -> None:
    mcmeta = {
        "pack": {
            "pack_format": PACK_FORMAT,
            "description": "Reforged — 3D weapons & tools (1.21.1)",
        }
    }
    PACK_DIR.mkdir(parents=True, exist_ok=True)
    (PACK_DIR / "pack.mcmeta").write_text(
        json.dumps(mcmeta, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def main() -> None:
    write_pack_mcmeta()
    for material, item_id in ITEMS:
        model = export_item(material, item_id)
        print(f"Exported {item_id}: {len(model['elements'])} elements")
    for item_id, model in export_bow_states():
        print(f"Exported {item_id}: {len(model['elements'])} elements")


if __name__ == "__main__":
    main()
