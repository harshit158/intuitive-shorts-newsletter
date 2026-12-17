---
path: inference-engineering
day: 2
dot: prefill-vs-decode
status: drafted
published:
url:
---

# Day 2: Prefill vs decode: one matrix-matrix, then N matrix-vector

Week: 1 (Anatomy of a `generate()` call)
Builds on: day 1
Leads to: day 3
Core insight: both phases load the same 13.5 GB of 7B weights. A 1k-token prefill does 1000× the useful maths per load.

Format: image carousel (5 images) with minimal text. The images carry the explanation; the text carries the hook and the one number.

## Note

⚙ Inference Engineering · Day 2

**Every generate() call is two different workloads wearing one API.**

Prefill pushes the whole prompt through the model in one wide pass. Decode then pushes one token per pass, again and again.

> Both read the same 13.5 GB of weights. Prefill gets 1,000 tokens of maths out of that read. Decode gets 1.

Swipe through for why that one ratio splits serving in two. 👉

→ Day 3 tomorrow: the KV cache

## Media

Attach to the note in this order (not part of the pasted text). The first image is the one the feed shows, so it must work alone.

![1. Same 13.5 GB, 1,000× the work](day-02-1.gif)
![2. generate() is a loop](day-02-2.gif)
![3. Same W, two shapes](day-02-3.gif)
![4. Maths per byte read](day-02-4.gif)
![5. Two phases, two bottlenecks](day-02-5.gif)

All five are animated GIFs: 1080 × 1080, 8.5 to 11.8 s loops, 0.2 to 0.4 MB each. Each GIF starts on the finished slide, so a feed that shows only the first frame still shows the whole picture.

- 1: prefill's rows stack up and slide into the weights (which flash as they are read), then decode's single row does the same, then the "1,000× the maths per read" payoff.
- 2: prefill rises as one column; decode passes land one at a time; a counter adds 13.5 GB per pass, because every pass reads all the weights again.
- 3: each row multiplies through W (W flashes as it is read) and its output fills in: a full 1000 × 4096 block, then one thin row.
- 4: the read and maths bars grow; decode's maths bar barely moves; then the ratios and the payoff.
- 5: the comparison fills in row by row, prefill then decode, ending on the closing line.

Source (frontend repo): `.claude/skills/note-carousel/examples/day-02-prefill-vs-decode.mjs`, built with the note-carousel skill. Rebuild from the frontend root with `node .claude/skills/note-carousel/examples/day-02-prefill-vs-decode.mjs [N ...] --copy ../intuitive-dots-newsletter/notes/inference-engineering/day-02`.

What each image shows:

### 1. Hook: same weights, different work

- Title: "Same 13.5 GB. 1,000× the work."
- Visual: one large weights block (Llama-2-7B, 13.5 GB) in the centre. From the left, a tall stack of 1,000 token rows enters it (labelled "prefill"). From the right, a single thin row enters it (labelled "decode").
- Purpose: stops the scroll; the contrast in height is the whole story.

### 2. The loop: one wide pass, then many thin ones

- Title: "generate() is a loop"
- Visual: a timeline. Step 1 is one wide bar covering the whole prompt (1,000 tokens, "prefill"). Steps 2, 3, 4 … N are thin bars, one token each ("decode"), each arrow waiting on the previous one.
- Caption: "Pass 1 sees the whole prompt. Every pass after sees one new token."
- Links back to day 1 (dependent passes).

### 3. The shapes

- Title: "Same W, two shapes"
- Visual, two rows, with the weight matrix drawn the same size in both:
  - Prefill: [1000 × 4096] · [4096 × 4096] → [1000 × 4096]
  - Decode: [1 × 4096] · [4096 × 4096] → [1 × 4096]
- Caption: "Same weight matrix. Prefill multiplies 1,000 rows through it. Decode, one."

### 4. The ratio (core insight)

- Title: "Maths per byte read"
- Visual: two bars sharing an identical "weights read: 13.5 GB" bar on top; below, "maths done" bars at log-ish scale.
  - Prefill (1,000 tokens): ≈ 13.5 TFLOP → ≈ 1,000 FLOPs per byte
  - Decode (1 token): ≈ 13.5 GFLOP → ≈ 1 FLOP per byte
- Footnote, small: "≈ 2 × parameters FLOPs per token. Llama-2-7B, fp16."

### 5. So what

- Title: "Two phases, two bottlenecks"
- Visual: two columns.
  - Prefill → limited by arithmetic → sets time to first token
  - Decode → limited by memory reads → sets streaming speed
- Footer: "That's why every serious engine tunes them separately. Next: the KV cache."

## Options considered

- 4 images instead of 5: merge 2 into 3 (put the timeline above the shapes). Use this if the shapes image feels thin.
- A timing image (1,000 tokens at H100 peak: prefill ≈ 14 ms, decode ≈ 4 s) is striking but uses the bandwidth division that day 11 is built around, so it is held back.
