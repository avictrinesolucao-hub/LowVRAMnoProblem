"""Write a WanGP job for one 5 s, 1080x1920 (9:16) MiniMax H3 clip with the Singularity V2 1080p recipe.

Usage:
  python scripts/make_job.py --prompt prompt.txt --ref face.png --ref outfit.png --out jobs/shot1.json
  python scripts/make_job.py ... --landscape        # 1920x1088 instead of 1088x1920
  python scripts/make_job.py ... --model 20b        # pruned 20B (smaller download, see README)

The prompt file holds the H3 structured prompt (see prompts/TEMPLATE.md).
The job is written ASCII-escaped, which WanGP needs.
"""
import argparse, json
from pathlib import Path

RECIPE = {
    "config": "distilled_4b,sol_int8",           # 4B text encoder + Sol int8 VAE (~4x faster decode)
    "video_length": 124,                          # ~5 s at 24 fps
    "num_inference_steps": 4,                     # phase 1: draft at half size, turbo 4-step LoRA
    "guidance_phases": 2,
    "num_inference_steps2": 2,                    # phase 2: 2K IC regenerate, 2 steps
    "custom_sigmas": "; 0.696852, 0.468753",      # phase-2 sigmas on the HyperFlow 8-step grid
    "sample_solver": "euler",
    "flow_shift": 12,
    "multi_prompts_gen_type": "FG",               # one prompt, even with line breaks
    "video_prompt_type": "I",                     # reference images, untiled phase 2 (fits 8 GB VRAM)
    "audio_prompt_type": "",
    "activated_loras": [
        "minimax_h3_lightx2v_ref2v_turbo_4step_alpha8_v1.0_768p_bf16.safetensors",
        "minimax_h3_hyperflow_8step_lora_bf16.safetensors",
        "open_h3_regenerate_2k_ic_lora_bf16.safetensors",
        "minimax_h3_lms_v1.0_r64.safetensors",
    ],
    "loras_multipliers": "1;0 0;1 0;1 0;1|",      # turbo in phase 1 only, the other three in phase 2 only
    "overrides": "attention_mode='sol'",          # Sol sparse attention, ~2x faster
    "attention_sparsity": 2.5,                    # higher = faster but breaks composition (4.0 duplicated people)
}
MODEL_TYPES = {"33b": "minimax_h3_singularity_v2", "20b": "minimax_h3_singularity_v2_pruned"}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", required=True, help="text file with the structured H3 prompt")
    ap.add_argument("--ref", action="append", default=[], help="reference image (repeat, order = <Picture N>)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=21)
    ap.add_argument("--model", choices=list(MODEL_TYPES), default="33b")
    ap.add_argument("--landscape", action="store_true")
    a = ap.parse_args()

    refs = [str(Path(r).resolve()).replace("\\", "/") for r in a.ref]
    for r in refs:
        if not Path(r).exists():
            raise SystemExit(f"reference not found: {r}")
    job = {
        "model_type": MODEL_TYPES[a.model],
        "prompt": Path(a.prompt).read_text(encoding="utf-8").strip(),
        "resolution": "1920x1088" if a.landscape else "1088x1920",
        "seed": a.seed,
        **RECIPE,
    }
    if refs:
        job["image_refs"] = refs
    else:
        job["video_prompt_type"] = ""
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(job, indent=1, ensure_ascii=True), encoding="ascii")
    print(f"wrote {out}  ({job['model_type']}, {job['resolution']}, seed {a.seed}, {len(refs)} refs)")


if __name__ == "__main__":
    main()
