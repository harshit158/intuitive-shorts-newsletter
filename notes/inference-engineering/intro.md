---
path: inference-engineering
day: 0
dot:                          # optional: a path cover, e.g. from assets/cover/
status: drafted
published:
url:
---

# Intro: Inference Engineering, a daily path

Week: none (announces the path)
Builds on: none
Leads to: day 1
Core insight: the cost of a model now lives in serving it, and the hard parts of serving are mechanisms you can learn one at a time.

## Note

⚙ Inference Engineering · Intro

**Most of us learned how a transformer works. Far fewer of us know what actually happens after you call `generate()`.**

I'm in that second group too, so I'm going to fix it in public.

You train a model once. You serve it on every single request, for as long as it's live. That's where the latency comes from, where the GPU bill comes from, and honestly where most of the interesting engineering is these days.

So starting tomorrow, I'll post one idea a day, each with a small animation. At the end of each week I'll write a longer post that pulls the week together.

Here's roughly the plan:

- What one `generate()` call really does
- The hardware, and where the time actually goes
- Batching, paging and caching
- Attention kernels
- Quantisation
- Speculative decoding
- Running across multiple GPUs
- A look inside a real inference engine
- SLOs, capacity and cost

Each note sticks to one thing (a number or a mechanism) that you can check yourself, and only builds on what came before.

If you know transformers but have never had to serve one, this is for you. By the end you should be able to follow a single request through a production stack and say where every millisecond and every dollar goes.

→ Tomorrow, Day 1: why training and inference are such different beasts
