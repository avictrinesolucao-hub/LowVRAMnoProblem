# LowVRAMnoProblem

**MiniMax H3 Singularity V2 at 1080p on an 8 GB GPU.**

Make **5-second 1080x1920 video clips with sound** on your own PC with
[MiniMax H3](https://huggingface.co/MiniMaxAI/MiniMax-H3) and the community
[Singularity V2](https://huggingface.co/WarmBloodAban/Minimax-h3_Singularity) fine-tune, through
[WanGP](https://github.com/deepbeepmeep/Wan2GP), on a GPU with **8 GB of VRAM**.

This repo is two things:

- a **recipe**: settings that render a 33B-parameter H3 model at 1080p in about 16 minutes per clip on an
  RTX 4060 8 GB, down from about 43 minutes with the stock 2K settings, plus a prompt pattern for real-looking
  skin that keeps glasses and other accessories;
- a **Claude Code skill** (`SKILL.md`), so an agent can install, prompt and render with it for you.

No paid API and no cloud GPU are involved, and the scripts need nothing beyond Python and WanGP.

## Results on an RTX 4060 8 GB (Windows 10, 32 GB RAM)

Same prompt, same reference images and same seed for every row. Each clip is 5 s at 1088x1920. Times are
wall-clock and include loading the model.

| Setup | Time per clip | Result |
| --- | --- | --- |
| H3 33B, stock 2K regenerate settings | 43.4 min | reference |
| H3 33B + this recipe | 14.9 min | clean face, correct scene |
| **Singularity V2 33B + this recipe + skin prompt** | **15.6 min** | more natural light and textures, real-looking skin, accessories kept |
| **Singularity V2 pruned 20B + same recipe and prompt** (`--model 20b`) | **14.4 min** | close to the 33B: face, glasses and scene kept; a large prop started smaller in the first second |
| 33B, 1 phase-2 step instead of 2 | ~9 min | eyes and glasses go soft |

The 20B is a 21 GB download instead of 34 GB and is about a minute faster. The 33B followed the prompt a
little more closely in this test (one seed), so it stays the default.

## What the recipe does

H3's "Regenerate 2K IC" mode renders in two phases. It first drafts the clip at half size, then regenerates
it at full size with an in-context LoRA. The recipe makes both phases cheaper:

| Change | Effect |
| --- | --- |
| **Sol sparse attention** (`attention_mode='sol'`, sparsity 2.5) | about 2x faster, with no visible loss at 2.5 |
| **Sol int8 VAE** (`config: distilled_4b,sol_int8`) | the final decode drops from ~72 s to ~21 s |
| **Lightx2v Ref2V turbo 4-step LoRA** in phase 1 | 4 draft steps instead of 8 |
| **2 phase-2 steps**, on the HyperFlow sigma grid `0.696852, 0.468753` | the biggest saving; 1 step is faster but blurs faces |
| **Untiled phase 2** (`video_prompt_type: "I"`) | fits in 8 GB and is faster than 4 tiles |
| **Profile 5** (`--profile 5 --perc-reserved-mem-max 0.3`) | WanGP's very-low-RAM, low-VRAM mode, needed for the 34 GB weights |

The floor on this GPU is one full-size phase-2 step, which takes about 4.6 minutes. No setting goes below that
without breaking the image.

## Quick start

```bash
# 1. Install WanGP (see its README), then from this repo:
py scripts/download.py --wangp C:/path/to/Wan2GP            # 33B + 4 LoRAs, SHA-256 checked (~44 GB)

# 2. Write a prompt from prompts/TEMPLATE.md, then:
py scripts/make_job.py --prompt shot1.txt --ref face.png --ref place.png --out jobs/shot1.json
py scripts/render.py --wangp C:/path/to/Wan2GP jobs/shot1.json --out renders
```

On Linux or macOS, use `python` instead of `py`.

### As a Claude Code skill

Download [`lowvram-no-problem.zip`](https://github.com/avictrinesolucao-hub/LowVRAMnoProblem/releases/latest/download/lowvram-no-problem.zip)
from the [latest release](https://github.com/avictrinesolucao-hub/LowVRAMnoProblem/releases/latest) and unzip it
into `~/.claude/skills/`, so you get `~/.claude/skills/lowvram-no-problem/SKILL.md`. (Or copy this folder to
`~/.claude/skills/lowvram-no-problem/`.) Then ask Claude Code, for example, to "make a
1080p H3 clip of this person walking out of this shop".

## The prompt pattern

See [`prompts/TEMPLATE.md`](prompts/TEMPLATE.md) for the full template and an example. In short:

1. Start `detailed_description` with `photorealistic, natural lighting, realistic textures`.
2. Add a real-skin sentence: visible pores, fine natural texture, subtle imperfections; matte, never waxy or
   plastic.
3. **Name every key accessory inside that sentence**, and add "always wears ... in every frame". With the
   skin sentence alone, the model dropped the subject's glasses.
4. Say how many people are in the shot, and restate the face at the end.

## Hardware notes

- **GPU:** tested only on an RTX 4060 with 8 GB of VRAM. Faster cards should scale roughly with compute.
- **RAM:** tested only with 32 GB. The 33B int8 weights are 34 GB, more than that RAM, and profile 5 still
  runs them. **Less RAM has not been tested.** If you try 16 GB, start with the pruned 20B
  (`--model 20b`, 21 GB), which uses profile 4. Please open an issue with your numbers either way.
- **20B pruned:** tested with the full 1080p recipe at profile 4: 14.4 min per clip (see the results table).
- **Disk:** ~70 GB (33B, LoRAs, text encoder, VAEs).

## Credits and licences

- The code and docs in this repo are MIT-licensed (see `LICENSE`).
- MiniMax H3 is by MiniMax, under the
  [MiniMax H3 Community License](https://huggingface.co/MiniMaxAI/MiniMax-H3). Singularity V2 is by
  WarmBloodAban. The int8 conversions and LoRAs are hosted by DeepBeepMeep, and WanGP is by DeepBeepMeep. Check
  each licence before any commercial use. This repo ships none of their weights.
