---
path: inference-engineering
day: 1
dot: 
status: drafted
published:
url:
---

# Day 1: Training vs inference: the asymmetry

Week: 1 (Anatomy of a `generate()` call)
Builds on: none
Leads to: day 2
Core insight: training covers a 2k-token sequence in 1 parallel pass; generating 2k tokens takes 2k dependent passes.

## Note

⚙ Inference Engineering · Week 1 ●○○○○○○ · 1/63

**Training sees the whole sentence at once. Inference has to earn every word.**

In training, teacher forcing and the causal mask let the model predict all 2,000 next-tokens of a sequence in one forward pass. One forward, one backward, one optimiser step: a few huge, parallel matrix multiplies.

Inference has no target. Token t+1 does not exist until token t has been sampled, so the work cannot be spread across positions.

> Training: 2,000 tokens in 1 pass. Inference: 2,000 tokens in 2,000 dependent passes.

Each inference pass is cheaper, with no backward and no optimiser. But each one pushes a single new row through every weight matrix in the model, and a GPU built for wide matrix multiplies sits mostly idle doing it. Week 2 puts a number on how idle.

That flip, from a few wide steps to many thin ones, is why serving needs its own engineering.

→ 2/63 tomorrow: prefill vs decode
