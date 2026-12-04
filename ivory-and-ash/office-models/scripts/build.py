"""Build and export the models.

    Blender --background --python scripts/build.py              # everything
    Blender --background --python scripts/build.py -- van coin  # only these
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
import build_houses, build_office, build_van, build_person, build_props, build_landmarks

BUILD, EXPORT = {}, {}
for mod in (build_houses, build_office, build_van, build_person, build_props, build_landmarks):
    BUILD.update(mod.BUILD)
    EXPORT.update(getattr(mod, "EXPORT", {}))

names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else list(BUILD)
for name in names:
    lib.reset()
    BUILD[name]()
    lib.export(name, **EXPORT.get(name, {}))
