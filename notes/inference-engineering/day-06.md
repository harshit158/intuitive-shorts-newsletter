---
path: inference-engineering
day: 6
dot: softmax-temperature
status: drafted
published:
url:
---

# Day 6: Sampling: temperature, top-k, top-p, min-p, and their order

Week: 1 (Anatomy of a `generate()` call)
Builds on: day 2
Leads to: day 7
Core insight: the same knobs in a different order keep a different set of tokens.

## Note

⚙ Inference Engineering · Week 1 ●●●●●●○ · 6/63

**The model never picks a word. It hands you 128,000 numbers, and a chain of filters decides.**

The last position of each forward pass yields one logit per vocabulary entry. The sampler turns them into one token:

- Temperature divides the logits before softmax. Below 1 sharpens, above 1 flattens, 0 is greedy argmax. (Short #11 has the maths.)
- Top-k keeps the k highest.
- Top-p keeps the smallest set whose probabilities sum to p, so the candidate count grows when the model is unsure.
- Min-p keeps every token with at least p × the top token's probability, a cut-off that tightens as confidence rises.

The chain runs in order, and order matters. Top-p after temperature 1.5 sees a flatter distribution and lets more tokens through than top-p before it.

> Same model, same prompt, same knobs, different order → a different set of candidates.

Sampling is cheap beside the forward pass, but it is the only stage that makes two runs differ. Week 6 exploits that.

← 5/63 KV cache size · → 7/63 Tokens, not words
