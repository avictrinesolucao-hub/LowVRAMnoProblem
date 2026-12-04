"""Render one or more WanGP job files headless, one after another, and print the time each took.

Usage:  python scripts/render.py --wangp C:/path/to/Wan2GP jobs/shot1.json [jobs/shot2.json ...] [--out renders]

Memory profile: 5 (WanGP "very low RAM, low VRAM") for the 33B, 4 for the 20B, unless --profile is given.
Runs one job at a time: two video jobs on one 8 GB GPU will run out of memory.
"""
import argparse, json, os, subprocess, sys, time
from pathlib import Path


def wangp_python(root: Path) -> str:
    for p in (root / ".venv/Scripts/python.exe", root / ".venv/bin/python", root / "venv/Scripts/python.exe", root / "venv/bin/python"):
        if p.exists():
            return str(p)
    return sys.executable


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--wangp", required=True, help="WanGP folder (the one with wgp.py)")
    ap.add_argument("jobs", nargs="+")
    ap.add_argument("--out", default="renders")
    ap.add_argument("--profile", type=int)
    a = ap.parse_args()
    root = Path(a.wangp).resolve()
    py = wangp_python(root)
    for job in map(Path, a.jobs):
        model = json.loads(job.read_text(encoding="ascii"))["model_type"]
        profile = a.profile or (4 if model.endswith("_pruned") else 5)
        out = Path(a.out).resolve() / job.stem
        out.mkdir(parents=True, exist_ok=True)
        log = out / "wangp.log"
        t = time.time()
        print(f"{job.name}: rendering with {model}, profile {profile} -> {out}", flush=True)
        with open(log, "w", encoding="utf-8", errors="replace") as f:
            code = subprocess.call([py, "wgp.py", "--process", str(job.resolve()), "--output-dir", str(out),
                                    "--profile", str(profile), "--perc-reserved-mem-max", "0.3"],
                                   cwd=root, stdout=f, stderr=subprocess.STDOUT, env=os.environ.copy())
        mins = (time.time() - t) / 60
        videos = sorted(out.glob("*.mp4"))
        if code or not videos:
            print(f"{job.name}: FAILED after {mins:.1f} min (exit {code}); see {log}", flush=True)
        else:
            print(f"{job.name}: done in {mins:.1f} min -> {videos[-1]}", flush=True)


if __name__ == "__main__":
    main()
