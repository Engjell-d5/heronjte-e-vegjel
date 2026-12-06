"""Build the game's 3D models with lowpoly-forge.

Run with lowpoly-forge's own Python:
  <lowpoly-forge>/.venv/Scripts/python.exe build/3d/forge_build.py <model> [--export]

<model> is a script name in this folder (pufi, tigri, roboti). Each run starts the asset fresh,
runs the modelling script, saves a preview contact sheet next to the script (<model>.preview.png),
and with --export writes the validated GLB to models/<model>.glb at the repo root.
"""
import json
import os
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
WORKSPACE = Path(os.environ.get("LOWPOLY_FORGE_WORKSPACE", str(HERE / ".forge-workspace")))
os.environ["LOWPOLY_FORGE_WORKSPACE"] = str(WORKSPACE)

from lowpoly_forge.server import app  # noqa: E402  (needs the env var set first)


def main() -> int:
    name = sys.argv[1]
    export = "--export" in sys.argv
    script = (HERE / f"{name}.py").read_text(encoding="utf-8")
    shutil.rmtree(WORKSPACE / name, ignore_errors=True)
    print(app.create_asset(name, "prop", "web-light"))
    result = app.run_geometry_script(name, script)
    print(result[:3000])
    if result.startswith("script failed"):
        return 1
    for views, suffix in (("front,3q,right", "preview"), ("back,left,top", "preview2")):
        img = app.render_preview(name, views=views, size=360)
        (HERE / f"{name}.{suffix}.png").write_bytes(img.data)
    print("validate:", app.validate_mesh(name)[:2000])
    if export:
        report = json.loads(app.export_asset(name))
        print("export:", json.dumps(report, indent=1)[:2500])
        glb = next((WORKSPACE / name / "export").glob("*.glb"), None)
        if glb is None:
            return 1
        out = REPO / "models" / f"{name}.glb"
        out.parent.mkdir(exist_ok=True)
        shutil.copyfile(glb, out)
        print("wrote", out, out.stat().st_size, "bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
