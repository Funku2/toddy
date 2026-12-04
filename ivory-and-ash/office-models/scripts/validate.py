"""Check every .glb in ./models against the delivery rules.  Plain Python 3, no Blender.

    python3 scripts/validate.py
"""
import json, os, struct, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS = os.environ.get("MODELS_DIR") or os.path.join(ROOT, "models")

EXPECT = {
    "house_a": "Wall Roof Trim Door Window", "house_b": "Wall Roof Trim Door Window",
    "house_c": "Wall Roof Trim Door Window", "scaffold": "Metal Wood Paint",
    "office": "Wall Roof Trim Door Window Sign Flag", "van": "Body Stripe Glass Tyre Metal",
    "person": "Shirt Trousers Skin Hair", "tree_a": "Leaf Trunk", "tree_b": "Leaf Trunk",
    "mailbox": "Post Box Flag", "lamp": "Metal Light", "envelope": "Paper Seal",
    "coin": "Coin", "cloud": "Cloud",
    "mark_lead": "Accent Flag Metal Paper Seal Slate Wood",
    "mark_estimating": "Accent Glass Ink Metal Paper Stone Trim Wood",
    "mark_quoted": "Accent Glass Gold Ink Paper Slate Wood",
    "mark_sold": "Accent Gold Metal Paper Stone Trim",
    "mark_in_progress": "Accent Metal Paper Trim Wood",
    "mark_complete": "Accent Gold Paper Stone Trim",
    "mark_closed": "Accent Gold Metal Slate Stone Trim",
}


def read(path):
    with open(path, "rb") as fh:
        magic, _, _ = struct.unpack("<4sII", fh.read(12))
        assert magic == b"glTF"
        n, kind = struct.unpack("<I4s", fh.read(8))
        assert kind == b"JSON"
        return json.loads(fh.read(n))


total, bad = 0, 0
print(f"{'model':10} {'KB':>5}  {'w x d x h (m)':20} {'centre x,z / min y':22} notes")
for name, want in EXPECT.items():
    path = os.path.join(MODELS, name + ".glb")
    if not os.path.exists(path):
        print(f"{name:10} MISSING")
        bad += 1
        continue
    g = read(path)
    size = os.path.getsize(path)
    total += size
    notes = []
    lo, hi = [1e9] * 3, [-1e9] * 3
    for node in g.get("nodes", []):
        if "mesh" not in node:
            continue
        if any(abs(v) > 1e-6 for v in node.get("translation", [0, 0, 0])) or \
                "rotation" in node or "scale" in node or "matrix" in node:
            notes.append(f"node '{node.get('name')}' has a transform")
        for prim in g["meshes"][node["mesh"]]["primitives"]:
            acc = g["accessors"][prim["attributes"]["POSITION"]]
            for i in range(3):
                lo[i] = min(lo[i], acc["min"][i])
                hi[i] = max(hi[i], acc["max"][i])
            if "extensions" in prim:
                notes.append("primitive extensions: " + ",".join(prim["extensions"]))
    have = {m["name"] for m in g.get("materials", [])}
    if have != set(want.split()):
        notes.append(f"materials {sorted(have)} != {sorted(want.split())}")
    for m in g.get("materials", []):
        pbr = m.get("pbrMetallicRoughness", {})
        if any(k.endswith("Texture") for k in list(pbr) + list(m)):
            notes.append(f"{m['name']} uses a texture")
    if g.get("images") or g.get("textures"):
        notes.append("contains images/textures")
    ext = set(g.get("extensionsUsed", []))
    if ext:
        notes.append("extensions: " + ",".join(sorted(ext)))
    if ext & {"KHR_draco_mesh_compression", "EXT_meshopt_compression"}:
        notes.append("COMPRESSED")
    if size > 300 * 1024:
        notes.append("over 300 KB")
    cx, cz = (lo[0] + hi[0]) / 2, (lo[2] + hi[2]) / 2
    if abs(cx) > 0.01 or abs(cz) > 0.01 or abs(lo[1]) > 0.01:
        notes.append("origin not at footprint centre / ground")
    emis = [m["name"] for m in g.get("materials", []) if any(m.get("emissiveFactor", [0]))]
    info = []
    if emis:
        info.append("emissive: " + ",".join(emis))
    if g.get("animations"):
        info.append("animations: " + ",".join(
            f"{a['name']}" for a in g["animations"]))
    dims = f"{hi[0] - lo[0]:.2f} x {hi[2] - lo[2]:.2f} x {hi[1] - lo[1]:.2f}"
    problems = [n for n in notes]
    bad += bool(problems)
    print(f"{name:10} {size / 1024:5.0f}  {dims:20} {cx:+.3f},{cz:+.3f} / {lo[1]:+.3f}     "
          + ("PROBLEM: " + "; ".join(problems) if problems else "ok")
          + ("  [" + "; ".join(info) + "]" if info else ""))
print(f"total {total / 1024:.0f} KB ({total / 1024 / 1024:.2f} MB), "
      f"{'all checks passed' if not bad else str(bad) + ' model(s) with problems'}")
sys.exit(1 if bad else 0)
