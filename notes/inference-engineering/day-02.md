---
path: inference-engineering
day: 2
dot: 
status: drafted
published:
url:
---

# Day 2: Prefill vs decode: one matrix-matrix, then N matrix-vector

Week: 1 (Anatomy of a `generate()` call)
Builds on: day 1
Leads to: day 3
Core insight: both phases load the same 13.5 GB of 7B weights; a 1k-token prefill does 1000× the useful maths per load.

## Note

⚙ Inference Engineering · Week 1 ●●○○○○○ · 2/63

**The first forward pass is a matrix-matrix multiply. Every pass after it is a matrix-vector multiply.**

generate() is a loop: run the model, take the distribution at the last position, sample one token, append it, repeat.

The first trip, prefill, pushes the whole prompt through at once. 1,000 prompt tokens form a [1000 × d] matrix that meets every weight matrix together.

Every later trip, decode, pushes one token. A [1 × d] row meets the same weight matrices.

> Both read the same 13.5 GB of Llama-2-7B weights from memory. Prefill gets 1,000 tokens of work out of that read. Decode gets 1.

That is why the two phases are tuned separately. Prefill is limited by arithmetic and sets the time to first token. Decode is limited by how fast weights stream out of memory and sets how fast words appear. Week 2 makes both precise.

← 1/63 Training vs inference · → 3/63 The KV cache
