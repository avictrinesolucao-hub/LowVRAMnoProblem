---
name: lowvram-no-problem
description: Make 5-second 1080x1920 (or 1920x1080) MiniMax H3 video clips with sound locally, on an 8 GB GPU, using the Singularity V2 33B fine-tune in WanGP with a tested fast recipe (~16 min per clip on an RTX 4060) and a prompt pattern that gives real-looking skin while keeping glasses and other accessories. Use when someone wants local/free H3 or Hailuo-style video at 1080p, wants to install or run Singularity V2, asks why faces look plastic or why an accessory disappears, or wants H3 to fit in 8 GB of VRAM.
---

# LowVRAMnoProblem: H3 Singularity V2 at 1080p on an 8 GB GPU

This skill makes one 5 s clip per job: 1088x1920 vertical (or 1920x1088), 24 fps, with synchronized sound,
from a structured prompt plus reference images. Everything runs locally in WanGP.

## 1. Check the machine

- NVIDIA GPU with **8 GB VRAM or more**. Tested on an RTX 4060 8 GB.
- System RAM: tested only with 32 GB. The 33B weights are 34 GB, and WanGP's memory profile 5 (very low RAM)
  still runs them. Less RAM is untested: try the pruned 20B (21 GB) first and tell the user it is untested.
- The pruned 20B (`--model 20b`) also runs the full 1080p recipe: 14.4 min per clip on the RTX 4060, with
  results close to the 33B. Offer it when disk space or download size matters.
- Disk: ~70 GB free for the 33B, the LoRAs and WanGP's own encoders.
- On Windows run Python as `py` (the `python3` command can be a Store shortcut).

## 2. Install (once)

1. Install WanGP: https://github.com/deepbeepmeep/Wan2GP (follow its README; it creates its own `.venv`).
   A recent version is needed: it ships the `minimax_h3_singularity_v2` model definitions.
2. Download the model and the four LoRAs with SHA-256 checks:
   `py scripts/download.py --wangp <WanGP folder>` (add `--model 20b` or `--model both` for the pruned 20B).
   Install `aria2c` first if you can: Hugging Face throttles single connections, and aria2c uses 16.
3. The first render also downloads the text encoder, VAEs and Sol VAE. Let it finish once.

## 3. Write the prompt

Copy `prompts/TEMPLATE.md` into a text file and fill it in. Follow its five rules, above all:
put `photorealistic, natural lighting, realistic textures` first, add the real-skin sentence, and **name every
key accessory (glasses, earrings, hat) inside that sentence** plus "always wears ... in every frame".
Without that, the skin improves but the model drops the accessory.

## 4. Make the job and render

```
py scripts/make_job.py --prompt shot1.txt --ref face.png --ref place.png --out jobs/shot1.json
py scripts/render.py --wangp <WanGP folder> jobs/shot1.json --out renders
```

- One job at a time on the GPU. `render.py` runs a list of jobs one after another.
- Expected time on an RTX 4060: ~16 min per clip (model load ~1 min, phase 1 ~40 s x 4 steps, phase 2 ~4.6 min x 2
  steps, decode ~25 s). A render during a big download or another GPU job can take 50% longer.
- Look at the result before making more shots with the same prompt. Change the seed (`--seed`) for another take.

## 5. If something goes wrong

| Symptom | Fix |
| --- | --- |
| Job skipped with "parses this prompt into N separate generation requests" | The job needs `"multi_prompts_gen_type": "FG"`. `make_job.py` sets it. |
| Log warns the HyperFlow LoRA "has no AdaLN offsets for this checkpoint (singularity_v2)" | Expected. It falls back to the base model's offsets, and the output was fine in testing. |
| A second person appears, or the sign or text in the scene is lost | Keep `attention_sparsity` at 2.5. A value of 4.0 saved only 30 s and broke the composition. Keep the "only one person" sentence. |
| Plastic, waxy skin | Add the real-skin sentence from the template. |
| An accessory disappears | Name it inside the skin sentence and add "always wears ... in every frame". |
| Out of memory | Close other GPU apps, keep `video_prompt_type` "I", and use profile 5. Try the 20B. |
| "ValueError ... no AdaLN offsets for (t, r)" | `custom_sigmas` must stay on the HyperFlow 8-step grid: `; 0.696852, 0.468753`. |

## What was tried and dropped (do not retry)

- `--compile` (torch.compile): crashes in phase 2 on Windows and makes phase 1 slower.
- One phase-2 step instead of two: ~9 min per clip, but eyes and glasses go soft.
- The 14B HyperFlow model at the same settings: faster, but it duplicated the person and lost scene text.
- Tiled phase 2 (`video_prompt_type` "I~"): slower than untiled, and untiled fits in 8 GB.
