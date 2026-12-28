"""Build and optionally check an editable Dancheng campus in a background Blender process.

Run with Python 3.10+ from any directory. The preflight check uses only the standard library.
"""
from __future__ import annotations
from pathlib import Path
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
FILENAME = "郸城一高与郸城一中_双校区精修版.blend"
WINDOWS_FONTS = ("simkai.ttf", "simsun.ttc", "simhei.ttf", "times.ttf", "arialbd.ttf")


def verify_sources():
    lock = ROOT / "assets/SHA256SUMS.txt"
    verified = {}
    for line in lock.read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        target = (ROOT / name).resolve()
        if not target.is_relative_to((ROOT / "assets").resolve()) or name in verified:
            raise ValueError("Invalid asset entry " + name)
        hasher = hashlib.sha256()
        with target.open("rb") as file:
            for part in iter(lambda: file.read(1024 * 1024), b""):
                hasher.update(part)
        if hasher.hexdigest() != digest:
            raise ValueError("Unexpected file contents " + name)
        verified[name] = digest
    props = json.loads((ROOT / "assets/pbr/manifest.json").read_text("utf-8"))
    if len(verified) != 56 or len(props) != 18:
        raise ValueError("Expected 55 binary resources and one manifest")
    for info in props.values():
        if set(info["files"]) != {"diff", "rough", "disp"}:
            raise ValueError(info["asset"])
        for channel, name in info["files"].items():
            if verified["assets/pbr/" + name] != info["sha256"][channel]:
                raise ValueError(name)
    n = 0
    for group in ("src", "尺度校核"):
        for file in (ROOT / group).iterdir():
            if file.suffix == ".py":
                compile(file.read_bytes(), str(file), "exec")
                n += 1
            if file.suffix == ".json":
                json.loads(file.read_text("utf-8"))
    print(f"Preflight OK. {n} scripts, 18 PBR sets and 1 HDR.", flush=True)


def executable(user_path):
    for x in (user_path, os.getenv("BLENDER"), "blender",
              "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe",
              "/Applications/Blender.app/Contents/MacOS/Blender"):
        if x and (path := shutil.which(x)):
            return path
        if x and x == user_path:
            raise ValueError(f"Blender executable does not exist: {user_path}")
    raise ValueError("Blender not found. Specify --blender followed by the executable path.")


def setup_fonts(args, env):
    if args.font_dir:
        env.pop("DC_FONT_FILE", None)
        env["DC_FONTS"] = str(args.font_dir.expanduser().resolve())
    elif args.font:
        env["DC_FONT_FILE"] = str(args.font.expanduser().resolve())
    single = env.get("DC_FONT_FILE")
    if single:
        font = Path(single).expanduser().resolve()
        if not font.is_file() or font.suffix.lower() not in {".ttf", ".ttc", ".otf"}:
            raise ValueError("Expected a readable CJK .ttf, .ttc or .otf font file.")
        env["DC_FONT_FILE"] = str(font)
        return
    fonts = Path(env.get("DC_FONTS", "C:/Windows/Fonts")).expanduser().resolve()
    missing = [x for x in WINDOWS_FONTS if not (fonts / x).is_file()]
    if missing:
        raise ValueError("Missing " + ", ".join(missing) + ". Use --font with a CJK font file.")
    env["DC_FONTS"] = str(fonts)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--blender", help="Path to the Blender executable")
    p.add_argument("--output", type=Path, default=ROOT / "build", help="New output directory")
    p.add_argument("--threads", type=int, default=6)
    fonts = p.add_mutually_exclusive_group()
    fonts.add_argument("--font", type=Path, help="Use one CJK font for all generated lettering")
    fonts.add_argument("--font-dir", type=Path, help="Directory containing the five Windows fonts")
    actions = p.add_mutually_exclusive_group()
    actions.add_argument("--check-only", action="store_true", help="Verify source and assets, then exit")
    actions.add_argument("--verify", action="store_true", help="Reopen the built file and run project checks")
    args = p.parse_args()
    verify_sources()
    if args.check_only:
        return
    if args.threads < 1:
        p.error("Use a positive thread count")
    blender = executable(args.blender)
    env = os.environ.copy()
    setup_fonts(args, env)
    target = args.output.expanduser().resolve()
    if target.exists() and (not target.is_dir() or any(target.iterdir())):
        p.error("Choose a new or empty --output directory. Existing files are left untouched.")
    target.mkdir(exist_ok=True, parents=True)
    model = target / FILENAME

    def run(script, *params, reopen=False):
        cmd = [blender, "-b", "--factory-startup", "--disable-autoexec"]
        if reopen:
            cmd.append(str(model))
        cmd.extend(["-t", str(args.threads), "-noaudio", "--python-exit-code", "1",
                    "-P", str(ROOT / "src" / script), "--"])
        subprocess.run(cmd + list(map(str, params)), cwd=ROOT, env=env, check=True)

    run("build.py", "--save", model)
    if not model.is_file() or model.stat().st_size == 0:
        raise RuntimeError("Blender did not write the requested model")
    if args.verify:
        (target / "资料").mkdir(exist_ok=True)
        run("verify.py", "--report", target / "模型核验.json", reopen=True)
        run("check_materials.py", "--out", target / "材质核验.json", reopen=True)
        run("check_site.py", "--out", target / "路面核验.json", reopen=True)
        run("check_edits.py", "--out", target / "编辑核验.json", reopen=True)
        run("index_handles.py", target)
        report = json.loads((target / "模型核验.json").read_text("utf-8"))
        if report.get("结论") != "通过":
            raise ValueError("See 模型核验.json")
        print("Reopen and inspection OK", flush=True)
    print(model)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
