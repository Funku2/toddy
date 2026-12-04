# Office 3D models: sources

Blender scripts that build the low-poly models in `../public/office-assets/models/`,
plus preview renders of each model (`preview/`, see `preview/contact_sheet.png`).

Needs Blender (built with 5.3) and, for the contact sheet, Python 3 with Pillow.
Run from this folder. `MODELS_DIR` points the scripts at the site's models folder;
without it they use `./models`.

    export MODELS_DIR="$PWD/../public/office-assets/models"
    BLENDER=/Applications/Blender.app/Contents/MacOS/Blender

    $BLENDER --background --python scripts/build.py              # all models
    $BLENDER --background --python scripts/build.py -- van coin  # only some
    python3 scripts/validate.py                                  # size, materials, origin checks
    $BLENDER --background --python scripts/render_previews.py
    python3 scripts/contact_sheet.py

The seven lot landmarks (`mark_*.glb`) are in `scripts/build_landmarks.py` and build with
`build.py` like the rest. To see them side by side without exporting:

    $BLENDER --background --python scripts/preview_landmarks.py
    python3 scripts/landmark_sheet.py

While building, X is width, Y is depth, Z is up and the front faces -Y; the export
turns that into +Y up with the front facing +Z. Colours live in `DEFAULTS` in
`scripts/lib.py`.
