---
path: inference-engineering
day: 7
dot: 
status: drafted
published:
url:
---

# Day 7: Tokens, not words

Week: 1 (Anatomy of a `generate()` call)
Builds on: day 2, day 5
Leads to: day 8
Core insight: English is about 1.3 tokens per word; many non-Latin scripts cost 3× or more for the same sentence, in money, latency and context.

## Note

⚙ Inference Engineering · Week 1 ●●●●●●● · 7/63

**Every cost in inference is per token, and the same sentence is not the same number of tokens in every language.**

A tokeniser splits text into subword pieces learned mostly from English-heavy data: "unbelievable" → "un", "believ", "able". Common English words get one token each. Under-represented scripts get chopped into many short pieces, sometimes single bytes.

> English averages about 1.3 tokens per word. Many non-Latin scripts take 3× or more tokens to say the same thing.

That multiplier lands everywhere at once. Three times the tokens is three times the decode passes, so three times the latency. Three times the KV cache, so a third of the concurrent users. Three times the bill, and a context window that holds a third as much.

max_tokens is a token budget too: 100 tokens is about 75 English words, and far fewer in Hindi.

← 6/63 Sampling · → 8/63 H100 by the numbers (Week 2 begins)
Week 1 in one post: [link to #18 when published]
