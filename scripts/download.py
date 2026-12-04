"""Download the Singularity V2 weights and the four LoRAs the 1080p recipe needs, with SHA-256 checks.

Usage:  python scripts/download.py --wangp C:/path/to/Wan2GP [--model 33b|20b|both]

Uses aria2c (16 connections, resumable) when it is on PATH, else a plain resumable HTTP download.
WanGP downloads the text encoder, VAEs and Sol VAE by itself on the first run.
"""
import argparse, hashlib, shutil, subprocess, sys, urllib.request
from pathlib import Path

HF = "https://huggingface.co/DeepBeepMeep/MiniMax-H3/resolve/main/"
MODELS = {
    "33b": ("Minimax-h3_Singularity_ref2va_v2_int8_convrot.safetensors",
            "7403b9199f4a6f3ca6e288f245dae86394c2832c4137f1267901afbe0518ebcc"),
    "20b": ("Minimax-h3_Singularity_ref2va_v2_pruned_int8_convrot.safetensors",
            "3fb1a0d75441b21f614f10a4e2e6e20bdc6806c215bcf95a3388f37dfa8aa965"),
}
LORAS = [
    ("minimax_h3_lightx2v_ref2v_turbo_4step_alpha8_v1.0_768p_bf16.safetensors",
     "92e8e2f987eea03955e5731df0baf1255460ccffc44ead94e05ca505f0e8579e"),
    ("minimax_h3_hyperflow_8step_lora_bf16.safetensors",
     "2b20b985178d4a2725ce2d9b60dbad8d7b9ec0b1e52f80585084237ad9d07e99"),
    ("open_h3_regenerate_2k_ic_lora_bf16.safetensors",
     "bcd6794d3028972e6adcd9f157fa0fdaa1b43b70fb7da889c3e6914e900cc571"),
    ("minimax_h3_lms_v1.0_r64.safetensors",
     "16f3195bc6bffa431c0598dc2031e520ba058b4fcbc9f104db9e3fdfdeacf60c"),
]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 24), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch(url: str, dest: Path, digest: str) -> None:
    if dest.exists() and not dest.with_name(dest.name + ".aria2").exists() and sha256(dest) == digest:
        print(f"ok (already there)  {dest.name}")
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    print(f"downloading         {dest.name}")
    if shutil.which("aria2c"):
        subprocess.run(["aria2c", "-x16", "-s16", "-c", "--file-allocation=none", "--console-log-level=warn",
                        f"--checksum=sha-256={digest}", "-d", str(dest.parent), "-o", dest.name, url], check=True)
    else:
        part = dest.with_name(dest.name + ".part")
        done = part.stat().st_size if part.exists() else 0
        req = urllib.request.Request(url, headers={"Range": f"bytes={done}-"} if done else {})
        with urllib.request.urlopen(req) as r, open(part, "ab" if done else "wb") as f:
            shutil.copyfileobj(r, f, 1 << 24)
        part.replace(dest)
        if sha256(dest) != digest:
            sys.exit(f"SHA-256 mismatch for {dest.name}: delete it and run again")
    print(f"ok                  {dest.name}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--wangp", required=True, help="WanGP folder (the one with wgp.py)")
    ap.add_argument("--model", choices=["33b", "20b", "both"], default="33b")
    a = ap.parse_args()
    root = Path(a.wangp)
    if not (root / "wgp.py").exists():
        sys.exit(f"wgp.py not found in {root}")
    for key in (["33b", "20b"] if a.model == "both" else [a.model]):
        name, digest = MODELS[key]
        fetch(HF + name, root / "ckpts" / name, digest)
    for name, digest in LORAS:
        fetch(HF + "loras/" + name, root / "loras" / "minimax_h3" / name, digest)


if __name__ == "__main__":
    main()
