---
path: inference-engineering
day: 4
dot: 
status: drafted
published:
url:
---

# Day 4: Why only K and V, and why the causal mask makes it legal

Week: 1 (Anatomy of a `generate()` call)
Builds on: day 3
Leads to: day 5
Core insight: Q is used once and thrown away; a BERT-style encoder cannot cache, because a new token changes every past state.

## Note

⚙ Inference Engineering · Week 1 ●●●●○○○ · 4/63

**The cache holds keys and values. Never queries, never attention outputs. The reason is the mask.**

At each decode step the newest token's query is dotted with every cached key, softmaxed, and used to weight every cached value. That query serves this one step and is never read again, so storing it would be pure waste.

Keys and values are the opposite. Every future token reads them, so keeping them saves work on every step.

But caching them is only correct if they never change. Under the causal mask, token 5's hidden state at every layer depends only on tokens 1 to 5. Token 6 cannot reach back and alter it.

> Causal mask → past states are frozen → K and V can be cached. Remove the mask and the cache is wrong.

A BERT-style encoder attends both ways. Add one token and every earlier representation shifts, so there is nothing to reuse. Decoder-only models are cacheable by construction.

← 3/63 The KV cache · → 5/63 KV cache size
