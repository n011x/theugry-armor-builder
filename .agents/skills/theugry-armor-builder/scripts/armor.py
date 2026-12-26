"""Offline tools for four-slot Blockbench Free projects. Python 3.9+, stdlib."""
import argparse
import base64
import json
import math
import struct
import sys
import uuid
import zlib
from pathlib import Path

SLOTS = ("head", "chest", "legs", "feet")
AXES = {"north": (0, 1), "south": (0, 1), "west": (2, 1), "east": (2, 1),
        "up": (0, 2), "down": (0, 2)}
PNG = b"\x89PNG\r\n\x1a\n"
PREFIX = "data:image/png;base64,"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def vector(v, length=3):
    return (isinstance(v, list) and len(v) == length and
            all(type(x) in (float, int) and math.isfinite(x) for x in v))


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def structure(model):
    """Return ownership and direct parents. Outliner labels need not be unique."""
    meta = model["meta"]
    require(meta["model_format"] == "free" and str(meta["format_version"]).startswith("5."),
            "Expected BBModel 5.x Free")
    groups = {g["uuid"]: g for g in model["groups"]}
    cubes = {c["uuid"]: c for c in model["elements"]}
    require(len(set(groups) | set(cubes)) == len(model["groups"]) + len(model["elements"]),
            "Duplicate UUID")
    owners, parents, slots, seen = {}, {}, {}, set()
    if any(not isinstance(key, str) or not key for key in (*groups, *cubes)):
        raise ValueError("Expected nonempty UUIDs")

    def visit(node, parent=None, slot=None):
        key = node if isinstance(node, str) else node["uuid"]
        require(key not in seen, f"Repeated outliner reference {key}")
        seen.add(key)
        parents[key] = parent
        if isinstance(node, str):
            c = cubes[key]
            tag = c["name"]
            require(slot is not None, f"{tag}: no slot")
            require(c["type"] == "cube" and not c.get("inflate") and not c.get("rescale"),
                    f"{tag}: only plain cuboids supported")
            require(all(vector(c.get(k)) for k in ("from", "to", "origin")) and
                    vector(c.get("rotation", [0]*3)) and all(b > a for a, b in zip(c["from"], c["to"])),
                    f"{tag}: invalid coordinates or nonpositive size")
            require(set(c["faces"]) == set(AXES), f"{tag}: expected six faces")
            if slot in SLOTS:
                require(c.get("export", True), f"{tag}: armor excluded from export")
            owners[key] = slot
            return
        group = groups[key]
        name = group["name"]
        require(vector(group["origin"]) and vector(group.get("rotation", [0]*3)),
                f"{name}: invalid transform")
        if parent is None:
            require(name == "armor_root", "Expected armor_root")
        elif parents[parent] is None:
            require(name in (*SLOTS, "L0_classic", "L0_slim") and name not in slots,
                    f"Unknown or duplicated branch {name}")
            slots[name] = key
            slot = name
            if name.startswith("L0_"):
                require(not group.get("visibility", True) and not group.get("export", True),
                        f"{name}: guide must be hidden and excluded from export")
        if slot in SLOTS or parent is None:
            require(group.get("export", True), f"{name}: excluded from export")
        for child in node["children"]:
            visit(child, key, slot)

    require(len(model["outliner"]) == 1, "Expected one root")
    visit(model["outliner"][0])
    require(seen == set(cubes) | set(groups), "Orphan element or group")
    require(len(slots) == 5 and set(slots) == set(owners.values()),
            "Expected four populated slots and one L0 branch")
    for slot, part in (("chest", "arm"), ("legs", "leg"), ("feet", "foot")):
        for side in "LR":
            key = part + "_" + side
            branch = [g for g in groups.values() if g["name"] == key and
                      parents[g["uuid"]] == slots[slot]]
            require(len(branch) == 1, f"Expected {slot}/{key}")
            if part == "foot":
                leg = next(g for g in groups.values() if g["name"] == "leg_" + side
                           and parents[g["uuid"]] == slots["legs"])
                for g, h in ((leg, branch[0]), (groups[slots["legs"]], groups[slots["feet"]])):
                    for attr in ("origin", "rotation"):
                        require(g.get(attr, [0]*3) == h.get(attr, [0]*3),
                                f"{key}: leg/foot {attr} mismatch")
    return owners, parents


def rectangles(model, density):
    for c in model["elements"]:
        size = [b - a for a, b in zip(c["from"], c["to"])]
        for face, (i, j) in AXES.items():
            yield c, face, max(1, round(size[i]*density)), max(1, round(size[j]*density))


def validate(model, density, pad, external=None):
    owners, parents = structure(model)
    require(len(model["textures"]) == 1, "Expected one embedded atlas")
    tex = model["textures"][0]
    w, h = (model["resolution"][k] for k in ("width", "height"))
    require(tex.get("source", "").startswith(PREFIX), "Missing embedded PNG")
    png = base64.b64decode(tex["source"][len(PREFIX):], validate=True)
    require(png.startswith(PNG) and png[12:16] == b"IHDR" and png[-8:-4] == b"IEND" and
            struct.unpack(">II", png[16:24]) == (w, h), "PNG size or header mismatch")
    for key, dim in (("width", w), ("height", h), ("uv_width", w), ("uv_height", h)):
        require(tex.get(key, dim) == dim, f"Atlas {key} mismatch")
    if external:
        require(Path(external).read_bytes() == png, "External PNG differs from embedded PNG")

    boxes = []
    for cube, name, dx, dy in rectangles(model, density):
        face = cube["faces"][name]
        tag = f"{cube['name']}[{cube['uuid'][:8]}].{name}"
        require(not cube.get("box_uv", model["meta"].get("box_uv", False)),
                f"{tag}: expected per-face UV")
        require(face.get("texture") == 0 and type(face["texture"]) is int,
                f"{tag}: missing atlas")
        uv = face["uv"]
        require(vector(uv, 4) and all(int(x) == x for x in uv), f"{tag}: non-integral UV")
        x, y, r, b = map(int, uv)
        x, r = sorted((x, r))
        y, b = sorted((y, b))
        require(face.get("rotation", 0) in (0, 90, 180, 270), f"{tag}: invalid UV rotation")
        if face.get("rotation", 0) in (90, 270):
            dx, dy = dy, dx
        require((r-x, b-y) == (dx, dy), f"{tag}: UV {r-x}x{b-y}, expected {dx}x{dy}")
        require(x >= pad and y >= pad and r+pad <= w and b+pad <= h,
                f"{tag}: UV outside atlas or insufficient border")
        boxes.append((x-pad, y-pad, r+pad, b+pad, tag))
    # Sweep along U, retaining just the rectangles still crossing this column.
    active = []
    for x, y, r, b, tag in sorted(boxes):
        active = [a for a in active if a[0] > x]
        for _, top, bottom, other in active:
            require(b <= top or bottom <= y, f"UV overlap including padding: {other}, {tag}")
        active.append((r, y, b, tag))
    return owners, parents


def normalized(node, defaults, transient=()):
    # The editor writes previously implicit defaults and persists its UI selection.
    return {k: v for k, v in node.items() if k not in transient and
            (k not in defaults or v != defaults[k])}


def group_state(model):
    defaults = dict(_static={"properties": {}, "temp_data": {}}, children=[], autouv=0,
                    color=0, locked=False, mirror_uv=False, reset=False, scope=0,
                    shade=True, rotation=[0]*3, visibility=True, export=True)
    return {g["uuid"]: normalized(g, defaults, ("isOpen", "primary_selected", "selected"))
            for g in model["groups"]}


def texture_state(model):
    defaults = dict(file_format="png", folder="", force_translucent=False, fps=7,
                    frame_interpolate=False, frame_order="", frame_order_type="loop",
                    frame_time=1, group="", layers_enabled=False, namespace="", particle=False,
                    path="", pbr_channel="color", render_mode="default", render_sides="auto",
                    scope=0, sync_to_project="", use_as_default=False, visible=True,
                    wrap_mode="limited")
    return [normalized(t, defaults, ("saved",)) for t in model["textures"]]


def compare(before, after, slot):
    """Strict geometry-only patch. Group edits or UV atlas edits need separate review."""
    old, tree = structure(before)
    new, new_tree = structure(after)
    require(old == new and tree == new_tree, "Membership or hierarchy changed")
    require(group_state(before) == group_state(after), "Changed group properties")
    require(texture_state(before) == texture_state(after), "Changed texture")
    for k in ("resolution", "meta", "animations"):
        require(before.get(k) == after.get(k), f"Changed {k} outside geometry-only scope")
    defaults = dict(rotation=[0]*3, locked=False, render_order="default", scope=0,
                    allow_mirror_modeling=True, visibility=True, export=True)
    originals = {c["uuid"]: normalized(c, defaults) for c in before["elements"]}
    changed = []
    for c in after["elements"]:
        if normalized(c, defaults) != originals[c["uuid"]]:
            require(new[c["uuid"]] == slot, f"{c['name']}: change outside {slot}")
            changed.append(c["name"])
    return changed


def corner(c, p):
    # Blockbench Free uses Euler ZYX. Both parts must share the parent frame.
    xyz = [x-y for x, y in zip(p, c["origin"])]
    for i, angle in enumerate(c.get("rotation", [0]*3)):
        a, b = xyz[i-2], xyz[i-1]
        t = math.radians(angle)
        xyz[i-2] = a*math.cos(t) - b*math.sin(t)
        xyz[i-1] = a*math.sin(t) + b*math.cos(t)
    return [x+y for x, y in zip(xyz, c["origin"])]


def joints(model, parents, names):
    """Nearest top-front corner on each of two adjacent trim pieces."""
    def parts(name):
        matches = [c for c in model["elements"] if c["name"] == name]
        require(matches, f"No cube named {name}")
        return matches

    def ends(c):
        return [corner(c, [x, c["to"][1], c["from"][2]]) for x in (c["from"][0], c["to"][0])]

    for a in parts(names[0]):
        candidates = [b for b in parts(names[1]) if b != a and
                      parents[a["uuid"]] == parents[b["uuid"]]]
        require(candidates, "Joint requires siblings")
        distance, key = min((math.dist(p, q), b["uuid"]) for b in candidates
                            for p in ends(a) for q in ends(b))
        yield f"{names[0]}[{a['uuid'][:8]}] / {names[1]}[{key[:8]}] corner distance {distance:.4f}"


def chunk(tag, payload):
    return (struct.pack(">I", len(payload)) + tag + payload +
            struct.pack(">I", zlib.crc32(tag + payload)))


def pack(model, density, pad, size, checker, filename):
    """Shelf pack with edge extrusion. Intentionally starts a fresh texture."""
    structure(model)
    require(len(model.get("textures", [])) <= 1 and not model.get("animations"),
            "Pack only an unanimated blockout with at most one texture")
    ordered = sorted(rectangles(model, density), key=lambda r: (-r[3], -r[2]))
    layout = []
    x = y = row = 0
    for c, face, w, h in ordered:
        if x + w + 2*pad > size:
            x, y, row = 0, y+row, 0
        require(w+2*pad <= size and y+h+2*pad <= size, "Atlas full, increase --size")
        layout.append((c, face, x+pad, y+pad, w, h))
        x += w + 2*pad
        row = max(row, h+2*pad)

    pixels = [bytearray(size*4) for _ in range(size)]
    for c, face, x, y, w, h in layout:
        c.update(box_uv=False, autouv=0)
        c["faces"][face] = {"uv": [x, y, x+w, y+h], "texture": 0}
        for j in range(h):
            if checker:
                line = b"".join(check_color(i, j) for i in range(w))
            else:
                line = bytes((166, 172, 178, 255))*w
            pixels[y+j][4*(x-pad):4*(x+w+pad)] = line[:4]*pad + line + line[-4:]*pad
        for j in range(pad):
            for dest, source in ((y-1-j, y), (y+h+j, y+h-1)):
                section = slice(4*(x-pad), 4*(x+w+pad))
                pixels[dest][section] = pixels[source][section]
    png = (PNG + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(b"".join(b"\0"+r for r in pixels))) + chunk(b"IEND", b""))
    model["meta"]["box_uv"] = False
    model["resolution"] = {"width": size, "height": size}
    model["textures"] = [dict(name=filename, id="0", uuid=str(uuid.uuid4()), internal=True,
                              width=size, height=size, uv_width=size, uv_height=size,
                              source=PREFIX+base64.b64encode(png).decode("ascii"))]
    return png


def check_color(x, y):
    if y == 0:
        return bytes((237, 72, 52, 255))
    if x == 0:
        return bytes((33, 219, 156, 255))
    return bytes((84, 99, 116, 255) if (x//4+y//4) % 2 else (203, 209, 214, 255))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    check = sub.add_parser("check", help="Inspect saved Free models without writing")
    check.add_argument("models", nargs="+", type=Path)
    check.add_argument("--atlas", type=Path)
    check.add_argument("--baseline", type=Path)
    check.add_argument("--slot", choices=SLOTS)
    check.add_argument("--joint", nargs=2, metavar=("TRIM", "BAND"))
    uv = sub.add_parser("pack", help="Create a new UV copy. Discards paint in that copy")
    uv.add_argument("model", type=Path)
    uv.add_argument("out", type=Path, help="New directory, must not exist")
    uv.add_argument("--size", type=int, choices=(128, 256, 512, 1024, 2048, 4096), default=1024)
    uv.add_argument("--checker", action="store_true")
    for p in (check, uv):
        p.add_argument("--density", type=float, default=8)
        p.add_argument("--padding", type=int, default=2)
    args = parser.parse_args()
    d, pad = args.density, args.padding
    if not math.isfinite(d) or d <= 0 or pad < 0:
        parser.error("Expected positive density and nonnegative padding")
    if args.action == "pack":
        model = load(args.model)
        png = pack(model, d, pad, args.size, args.checker, "atlas.png")
        validate(model, d, pad)
        args.out.mkdir(parents=True, exist_ok=False)
        (args.out / "atlas.png").write_bytes(png)
        (args.out / "armor.bbmodel").write_text(json.dumps(model, ensure_ascii=False), encoding="utf-8")
        print(f"{args.out}: new UV copy + atlas.png, previous paint excluded")
        return
    if bool(args.baseline) != bool(args.slot) or (len(args.models) > 1 and (args.atlas or args.baseline)):
        parser.error("Use --baseline with --slot. Baseline and atlas require one model")
    for path in args.models:
        model = load(path)
        owners, parents = validate(model, d, pad, args.atlas)
        if args.baseline:
            changes = compare(load(args.baseline), model, args.slot)
            print(f"{len(changes)} changed in {args.slot}: {', '.join(changes)}")
        if args.joint:
            for line in joints(model, parents, args.joint):
                print(line)
        counts = " ".join(f"{s}={list(owners.values()).count(s)}" for s in SLOTS)
        print(f"{path}: structure + UV OK, {counts}, {len(owners)*6} faces")


if __name__ == "__main__":
    try:
        main()
    except (OSError, KeyError, IndexError, TypeError, ValueError, OverflowError) as exc:
        sys.exit(f"ERROR: {exc}")
