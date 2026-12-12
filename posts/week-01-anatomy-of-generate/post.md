---
number:
path: inference-engineering
week: 1
dots: []
status: drafted
published:
url:
---

# #18 | Anatomy of a generate() call

Subtitle: Inference engineering, week 1 of 9. What actually happens between your prompt and the first streamed word.

## The question this week answers

You know how a transformer works. You have trained one, or at least fine-tuned one. Then someone asks you to serve it, and the vocabulary changes overnight: prefill, decode, KV cache, TTFT, tokens per second. None of it was in the training loop.

This week is about one function call, `model.generate(prompt)`, and what it does from the inside. By the end you will be able to look at any inference optimisation and say which of these seven mechanisms it is poking at. Everything in the following eight weeks is built on these.

## 1. Training sees the whole sentence, inference earns every word

In training the model receives the full target sequence. Teacher forcing and the causal mask let it predict every next-token at once, so a 2,000-token sequence costs one forward pass, one backward pass and one optimiser step. The work is enormous, but it is a few wide matrix multiplies that keep every tensor core busy.

Inference has no target. Token t+1 does not exist until token t has been sampled. So generating 2,000 tokens takes 2,000 forward passes, each waiting on the last. The backward pass and optimiser disappear, which makes each step cheaper, but each step now pushes a single row through every weight matrix in the model.

Hold on to this asymmetry. Training is a few huge parallel steps. Inference is many thin dependent ones, and a GPU built for wide multiplies sits mostly idle doing them. Week 2 puts a number on how idle.

[Animation: day-01]

## 2. One matrix-matrix pass, then N matrix-vector passes

Strip away the API and `generate()` is a loop:

```
tokens = tokenize(prompt)
while not done:
    logits = model(tokens)
    next_id = sample(logits[-1])
    tokens.append(next_id)
```

The first iteration, prefill, processes the whole prompt at once. A 1,000-token prompt is a [1000 × d] activation matrix, and every linear layer becomes a matrix-matrix multiply. Every later iteration, decode, processes one new token. The activation is a [1 × d] row, and every linear layer becomes a matrix-vector multiply.

Both iterations read the same weights from GPU memory: 13.5 GB for Llama-2-7B in fp16. Prefill gets 1,000 tokens of useful arithmetic out of that read. Decode gets one. That single ratio explains why prefill is limited by arithmetic and decode by memory bandwidth, why prefill sets the time to first token and decode sets the streaming speed, and why every serious engine tunes them separately.

[Animation: day-02]

## 3. The KV cache turns O(N²) into O(N)

Attention at position t needs a key and a value for every position up to t. In the naive loop above, the whole sequence goes back in each step, so K and V for every earlier token are recomputed every time. Step t costs t projections, and N steps cost 1 + 2 + … + N ≈ N² ÷ 2. At 1,000 tokens that is about 500,000 K/V projections per layer.

The fix is to compute each token's K and V once, store them, and on each step project only the newest token and append its column. That store is the KV cache. The same 1,000 tokens now cost 1,000 projections per layer, and decode really does process one token per step rather than just appearing to.

The saving grows with every token generated. So does the cache, which is the subject of section 5.

[Animation: day-03]

## 4. Why only K and V, and why the mask makes it legal

The cache never stores queries or attention outputs. At each decode step the newest token's query is dotted with every cached key, softmaxed, and used to weight every cached value. That query is used for this one row and never read again. Keys and values are the opposite: every future token reads them.

Caching them is only correct if they never change, and the causal mask is what guarantees it. Token 5's hidden state at every layer depends only on tokens 1 to 5. Token 6 cannot reach back and alter it, so K and V for token 5 are frozen the moment they are computed.

A BERT-style encoder attends in both directions. Append a token and every earlier representation shifts, so there is nothing to reuse. Decoder-only models are cacheable by construction. The same property makes it safe to share the cache for a common prompt prefix across requests, which Week 3 turns into prefix caching.

[Animation: day-04]

## 5. The KV cache has a formula, and it is bigger than you think

```
bytes per token = layers x 2 x kv_heads x head_dim x bytes_per_value
```

Llama-2-7B in fp16: 32 x 2 x 32 x 128 x 2 = 524,288 bytes. Half a megabyte per token of context. A 4,096-token conversation is 2 GB of cache. Sixteen of them at once is 32 GB, more than twice the 13.5 GB the weights occupy.

Llama-3-70B is ten times larger but uses grouped-query attention: 64 query heads share 8 KV heads. 80 x 2 x 8 x 128 x 2 = 327,680 bytes, about 320 KB per token, less than the 7B. Long contexts still overwhelm it. One 128k-token request needs 40 GB of cache, half an H100, before a second user arrives.

On an 80 GB GPU the cache, not the model, sets the ceiling on concurrent users. Read the formula as a list of levers. Fewer KV heads (GQA and MLA, Week 4). Fewer bytes per value (KV quantisation, Week 5). Fewer tokens retained (sliding windows, Week 4). Smarter allocation so no byte is wasted (PagedAttention, Week 3).

[Animation: day-05]

## 6. The model hands you 128,000 numbers. A chain of filters picks one.

The last position of each forward pass yields one logit per vocabulary entry. The sampler turns that into a token by running a chain of transforms.

Temperature divides the logits before softmax. Below 1 the distribution sharpens toward the top choice, above 1 it flattens, and 0 means greedy argmax. Short #11 goes through the maths. Top-k keeps the k highest logits. Top-p keeps the smallest set whose cumulative probability reaches p, so the candidate count grows when the model is uncertain. Min-p keeps every token whose probability is at least p times the top token's, a cut-off that tightens as the model grows confident.

The chain runs in a fixed order, and the order changes the result. Apply temperature 1.5 before top-p and the flatter distribution lets more tokens through. Apply it after and top-p has already decided the set. Engines document their order, and it is worth checking before you copy sampling settings from one engine to another.

Sampling runs on a [batch × vocab] tensor and is cheap next to the forward pass. It is also the only stage where the same model and prompt can produce different outputs, which matters for reproducibility and for the structured-output and speculative techniques in Week 6.

[Animation: day-06]

## 7. Tokens, not words

The loop stops on one of three conditions: the model samples its end-of-sequence token, the output matches a stop string, or the count reaches `max_tokens`. All three are counted in tokens, and so is everything else.

A tokeniser splits text into subword pieces learned mostly from English-heavy data. "unbelievable" becomes "un", "believ", "able". English averages about 1.3 tokens per word. Code, numbers and under-represented scripts are chopped finer, sometimes down to single bytes, and many non-Latin scripts take three times as many tokens or more to say the same thing.

That multiplier lands everywhere at once. Three times the tokens means three times the decode passes, so three times the latency. Three times the KV cache, so a third of the concurrent users. Three times the bill, and a context window that holds a third as much text. It is worth measuring your tokeniser on your real traffic early.

[Animation: day-07]

## The mental model

A request arrives as text and becomes tokens, at a rate that depends on the language. One wide prefill pass turns the prompt into a matrix-matrix workload and fills the KV cache. Then the loop runs one thin matrix-vector pass per token. Each pass reads every weight and the whole cache, appends one K/V column that the causal mask guarantees will never change, and ends in a sampler chain that collapses 128,000 logits into one id.

Two quantities fall out of this picture and follow us for the rest of the series: the number of loop iterations, and the cost of one iteration. Nearly all the engineering lives in the second.

## Next week

Week 2 asks where the time in one decode iteration actually goes. An H100 needs about 295 FLOPs for every byte it reads to keep its tensor cores busy, and batch-1 decode does about one. That gap, made precise with the roofline model, predicts decode speed with a single division and explains why batching, quantisation and speculative decoding all work.

## Notes in this week

- Day 1: Training vs inference: the asymmetry
- Day 2: Prefill vs decode: one matrix-matrix, then N matrix-vector
- Day 3: The KV cache: O(N²) to O(N)
- Day 4: Why only K and V, and why the causal mask makes it legal
- Day 5: KV cache size: the formula
- Day 6: Sampling: temperature, top-k, top-p, min-p, and their order
- Day 7: Tokens, not words
