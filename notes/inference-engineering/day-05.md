---
path: inference-engineering
day: 5
dot: kv-cache-estimation
status: drafted
published:
url:
---

# Day 5: KV cache size: the formula

Week: 1 (Anatomy of a `generate()` call)
Builds on: day 3, day 4
Leads to: day 6
Core insight: Llama-2-7B needs 0.5 MB per token; Llama-3-70B with GQA needs 320 KB per token, so one 128k context is 40 GB.

## Note

⚙ Inference Engineering · Week 1 ●●●●●○○ · 5/63

**Every token you keep in context costs memory in every layer, for as long as the request lives.**

The cache holds one key and one value vector per token, per layer, per KV head:

> bytes per token = layers × 2 × kv_heads × head_dim × bytes per value

Llama-2-7B in fp16: 32 × 2 × 32 × 128 × 2 ≈ 0.5 MB per token. A 4,096-token context is 2 GB, and sixteen such requests take 32 GB, more than twice the 13.5 GB of weights.

Llama-3-70B has 80 layers but only 8 KV heads: 80 × 2 × 8 × 128 × 2 ≈ 320 KB per token. Less per token than the 7B, yet one 128k-token context still needs 40 GB, half an H100.

On an 80 GB GPU the cache, not the model, decides how many users fit. Each factor is a lever: kv_heads (Week 4), bytes per value (Week 5), tokens kept (Week 4 again).

← 4/63 Why only K and V · → 6/63 Sampling
