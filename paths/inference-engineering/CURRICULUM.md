# Curriculum

63 days, 9 weeks. Each day is one Substack Note. Each week ends with a consolidated post.

Every day is one atomic mechanism with a core insight: a concrete number, formula or non-obvious claim that the note must land and the animation must make visible. Check numbers against primary sources when the day is written.

Text status: `planned`, `drafted`, `published`. Animation status: `deferred`, `rendered`, `published`.

## Week 1: Anatomy of a `generate()` call

| Day | Title | Core insight | Note | Text | Animation |
|----:|-------|--------------|------|------|-----------|
| 1 | Training vs inference: the asymmetry | Training covers a 2k-token sequence in 1 parallel pass. Generating 2k tokens takes 2k dependent passes. | [day-01](../../notes/inference-engineering/day-01/day-01.md) | drafted | rendered |
| 2 | Prefill vs decode: one matrix-matrix, then N matrix-vector | Both load the same 13.5 GB of 7B weights. A 1k-token prefill does 1000× the useful maths per load. | [day-02](../../notes/inference-engineering/day-02/day-02.md) | drafted | deferred |
| 3 | The KV cache: O(N²) to O(N) | Without it, 1,000 tokens cost about 500,000 K/V projections per layer. With it, 1,000. | [day-03](../../notes/inference-engineering/day-03/day-03.md) | drafted | deferred |
| 4 | Why only K and V, and why the causal mask makes it legal | Q is used once and thrown away. A BERT-style encoder cannot cache, because a new token changes every past state. | [day-04](../../notes/inference-engineering/day-04/day-04.md) | drafted | deferred |
| 5 | KV cache size: the formula | Llama-2-7B: 0.5 MB per token. Llama-3-70B with GQA: 320 KB per token, so one 128k context is 40 GB. | [day-05](../../notes/inference-engineering/day-05/day-05.md) | drafted | rendered |
| 6 | Sampling: temperature, top-k, top-p, min-p, and their order | The same knobs in a different order keep a different set of tokens. | [day-06](../../notes/inference-engineering/day-06/day-06.md) | drafted | rendered |
| 7 | Tokens, not words | English is about 1.3 tokens per word. Many non-Latin scripts cost 3× or more for the same sentence, in money, latency and context. | [day-07](../../notes/inference-engineering/day-07/day-07.md) | drafted | deferred |

Weekly post: [week-01-post](../../posts/week-01-anatomy-of-generate/post.md), drafted.

## Week 2: Hardware reality, where time goes

| Day | Title | Core insight | Note | Text | Animation |
|----:|-------|--------------|------|------|-----------|
| 8 | The serving data path: disk → CPU → GPU | Weights move from storage to host RAM, then GPU HBM; each decode step moves weights and KV cache through HBM to the tensor cores. H100: 989 TFLOP/s ÷ 3.35 TB/s ≈ 295 FLOPs per byte, so the slowest link sets latency. | [day-08](../../notes/inference-engineering/day-08/day-08.md) | drafted | deferred |
| 9 | Arithmetic intensity is batch size | A [B × d] · [d × d] fp16 matmul does about B FLOPs per byte. Decode at batch 1 uses under 1% of the GPU. | notes/inference-engineering/day-09/day-09.md | planned | deferred |
| 10 | The roofline, with real workloads plotted | Batching moves the MLP right along the roofline. Decode attention stays put, because every sequence brings its own KV. | notes/inference-engineering/day-10/day-10.md | planned | deferred |
| 11 | Decode speed is a division | 3.35 TB/s ÷ 13.5 GB ≈ 250 tok/s is the hard ceiling for 7B fp16 at batch 1. | notes/inference-engineering/day-11/day-11.md | planned | deferred |
| 12 | Prefill FLOPs: the 2 · params · tokens rule | An 8k-token prompt on 70B is about 1.1 PFLOP, so over a second of TTFT even at peak. | notes/inference-engineering/day-12/day-12.md | planned | deferred |
| 13 | MFU vs MBU | A good decode kernel hits 80% of memory bandwidth while using about 1% of the FLOPs. Judge it by MBU. | notes/inference-engineering/day-13/day-13.md | planned | deferred |
| 14 | TTFT, TPOT and reading speed | People read about 5 to 10 tok/s, so faster chat streaming is invisible. TTFT is not, and agents feel every token. | notes/inference-engineering/day-14/day-14.md | planned | deferred |

Weekly post: posts/week-02-<slug>/post.md, planned.

## Week 3: Batching, making decode worth it

| Day | Title | Core insight | Note | Text | Animation |
|----:|-------|--------------|------|------|-----------|
| 15 | Batching amortises weight reads | Batch 1 to 64: step time barely moves, throughput rises about 64×, until KV reads catch up with weight reads. | notes/inference-engineering/day-15/day-15.md | planned | deferred |
| 16 | Static batching waste | Utilisation ≈ mean output length ÷ max output length, often under 30%. | notes/inference-engineering/day-16/day-16.md | planned | deferred |
| 17 | Continuous batching | Scheduling per decode step instead of per request: finished slots refill on the next step. | notes/inference-engineering/day-17/day-17.md | planned | deferred |
| 18 | PagedAttention: KV in 16-token pages | Earlier systems used only 20 to 38% of KV memory for real tokens. Paging cuts the waste below 4%. | notes/inference-engineering/day-18/day-18.md | planned | deferred |
| 19 | Prefix caching: hash the pages, skip the prefill | A shared 2k-token system prompt is prefilled once, then every request reuses its pages. | notes/inference-engineering/day-19/day-19.md | planned | deferred |
| 20 | Chunked prefill | One 32k-token prompt stalls every decode in the batch. 512-token chunks let decodes ride along. | notes/inference-engineering/day-20/day-20.md | planned | deferred |
| 21 | Preemption: swap vs recompute | Out of KV memory, evict a request: copy its pages over PCIe or redo its prefill. Whichever is cheaper wins. | notes/inference-engineering/day-21/day-21.md | planned | deferred |

Weekly post: posts/week-03-<slug>/post.md, planned.

## Week 4: Attention efficiency, the kernel view

| Day | Title | Core insight | Note | Text | Animation |
|----:|-------|--------------|------|------|-----------|
| 22 | The N × N score matrix | At 32k tokens it is 2 GB per head per layer. Moving it costs more than computing it. | notes/inference-engineering/day-22/day-22.md | planned | deferred |
| 23 | Online softmax | A running max and a rescale by e^(m_old − m_new) give an exact softmax in one pass. | notes/inference-engineering/day-23/day-23.md | planned | deferred |
| 24 | FlashAttention: tiling and fusion | Same FLOPs, but the N × N matrix never touches HBM. | notes/inference-engineering/day-24/day-24.md | planned | rendered |
| 25 | FlashDecoding: split-KV | One query and 32 heads keep 32 of 132 SMs busy. Splitting the KV along the sequence fills the rest. | notes/inference-engineering/day-25/day-25.md | planned | deferred |
| 26 | MQA and GQA | 64 query heads sharing 8 KV heads: 8× smaller cache, 8× more maths per KV byte read. | notes/inference-engineering/day-26/day-26.md | planned | deferred |
| 27 | MLA: cache a latent, not the heads | DeepSeek-V2 cuts KV by about 93%, and the up-projection is folded into the query. | notes/inference-engineering/day-27/day-27.md | planned | deferred |
| 28 | Sliding windows and attention sinks | Evicting token 0 breaks the model. Keeping 4 sink tokens restores it. | notes/inference-engineering/day-28/day-28.md | planned | deferred |

Weekly post: posts/week-04-<slug>/post.md, planned.

## Week 5: Compression, fewer bytes, faster decode

| Day | Title | Core insight | Note | Text | Animation |
|----:|-------|--------------|------|------|-----------|
| 29 | Exponent vs mantissa | bf16 keeps fp32's range, fp16 keeps precision, fp8 E4M3 tops out at 448. Each split exists for a reason. | notes/inference-engineering/day-29/day-29.md | planned | deferred |
| 30 | Scale, zero-point, granularity | One outlier ruins per-tensor int8. Group-128 int4 is really about 4.25 bits per weight. | notes/inference-engineering/day-30/day-30.md | planned | deferred |
| 31 | Weight-only int4 helps decode, not prefill | Decode reads 4× fewer bytes. Prefill pays a dequantise step on maths it was already bound by. | notes/inference-engineering/day-31/day-31.md | planned | deferred |
| 32 | GPTQ: push the error forward | Quantise one column, then nudge the remaining columns to cancel its error. | notes/inference-engineering/day-32/day-32.md | planned | deferred |
| 33 | Outliers: AWQ and SmoothQuant | About 1% of channels carry the outliers. Scale them so the difficulty moves from activations into weights. | notes/inference-engineering/day-33/day-33.md | planned | deferred |
| 34 | FP8 W8A8 | 2× the tensor-core FLOPs of bf16, if the scales track the activations. | notes/inference-engineering/day-34/day-34.md | planned | deferred |
| 35 | KV cache quantisation | An 8-bit cache doubles concurrent users. Keys have outlier channels, values do not. | notes/inference-engineering/day-35/day-35.md | planned | deferred |

Weekly post: posts/week-05-<slug>/post.md, planned.

## Week 6: Speculative and fast decoding

| Day | Title | Core insight | Note | Text | Animation |
|----:|-------|--------------|------|------|-----------|
| 36 | Decode has slack | Verifying 5 tokens costs about the same as decoding 1, because weight reads dominate. | notes/inference-engineering/day-36/day-36.md | planned | deferred |
| 37 | Rejection sampling keeps the output exact | Accept a draft with probability min(1, p ÷ q). On rejection, resample from max(0, p − q). | notes/inference-engineering/day-37/day-37.md | planned | deferred |
| 38 | Speedup maths | Expected tokens per step = (1 − α^(k+1)) ÷ (1 − α). α = 0.8, k = 4 gives 3.36. | notes/inference-engineering/day-38/day-38.md | planned | deferred |
| 39 | Medusa and EAGLE | Draft from the target model's own hidden state, with no second model to serve. | notes/inference-engineering/day-39/day-39.md | planned | deferred |
| 40 | Tree attention | A tree-shaped mask verifies many candidate branches in a single forward pass. | notes/inference-engineering/day-40/day-40.md | planned | deferred |
| 41 | Prompt-lookup decoding | When the output copies the input, the input is the draft. 2 to 4× on code edits, no extra model. | notes/inference-engineering/day-41/day-41.md | planned | deferred |
| 42 | Grammar masks and jump-forward | Tokens forced by a JSON grammar skip the forward pass entirely. | notes/inference-engineering/day-42/day-42.md | planned | deferred |

Weekly post: posts/week-06-<slug>/post.md, planned.

## Week 7: Distributed inference, beyond one GPU

| Day | Title | Core insight | Note | Text | Animation |
|----:|-------|--------------|------|------|-----------|
| 43 | The memory wall | 70B in fp16 is 140 GB. 405B is 810 GB, more than a whole 8 × 80 GB node. | notes/inference-engineering/day-43/day-43.md | planned | deferred |
| 44 | Tensor parallelism | Split columns, then rows: two all-reduces per layer, and no other communication. | notes/inference-engineering/day-44/day-44.md | planned | deferred |
| 45 | Why TP stays inside a node | NVLink 900 GB/s vs InfiniBand about 50 GB/s per GPU: an 18× cliff at the node edge. | notes/inference-engineering/day-45/day-45.md | planned | deferred |
| 46 | Pipeline parallelism and bubbles | Bubble = (p − 1) ÷ (m + p − 1). Pipelining makes a model fit but never makes one token faster. | notes/inference-engineering/day-46/day-46.md | planned | deferred |
| 47 | MoE: active vs total parameters | Mixtral reads 13B parameters per token at batch 1, but nearly all 47B at batch 64. | notes/inference-engineering/day-47/day-47.md | planned | deferred |
| 48 | Expert parallelism and all-to-all | Tokens travel to their experts and back every layer. Hot experts set the pace, so they get replicas. | notes/inference-engineering/day-48/day-48.md | planned | deferred |
| 49 | Prefill-decode disaggregation | Moving 2 GB of KV over 50 GB/s costs 40 ms, paid once to stop prefill from stalling decode. | notes/inference-engineering/day-49/day-49.md | planned | deferred |

Weekly post: posts/week-07-<slug>/post.md, planned.

## Week 8: Inside an inference engine

| Day | Title | Core insight | Note | Text | Animation |
|----:|-------|--------------|------|------|-----------|
| 50 | The CPU is the hidden bottleneck | Scheduling, sampling and detokenising take milliseconds per step, beside a GPU step of a few milliseconds. | notes/inference-engineering/day-50/day-50.md | planned | deferred |
| 51 | CUDA graphs | Hundreds of kernels at about 5 µs launch each. Capture once per batch-size bucket, replay with one launch. | notes/inference-engineering/day-51/day-51.md | planned | deferred |
| 52 | Kernel fusion | Every unfused elementwise op is a full round trip to HBM. Fuse RMSNorm + residual, QKV, SwiGLU. | notes/inference-engineering/day-52/day-52.md | planned | deferred |
| 53 | Overlap scheduling | Plan step t + 1 on the CPU while the GPU runs step t, and the CPU cost disappears. | notes/inference-engineering/day-53/day-53.md | planned | deferred |
| 54 | Streaming detokenisation and stop strings | One emoji can span 3 tokens, and a stop string can start mid-token. Hold back bytes until they are safe. | notes/inference-engineering/day-54/day-54.md | planned | deferred |
| 55 | Sampling at vocabulary scale | Top-p over 128k entries without a full sort, for every sequence in the batch. | notes/inference-engineering/day-55/day-55.md | planned | deferred |
| 56 | Multi-LoRA serving | One base model, many adapters, one batch: a rank-16 adapter is under 1% of a 7B model's bytes. | notes/inference-engineering/day-56/day-56.md | planned | deferred |

Weekly post: posts/week-08-<slug>/post.md, planned.

## Week 9: Production, SLOs, capacity, cost

| Day | Title | Core insight | Note | Text | Animation |
|----:|-------|--------------|------|------|-----------|
| 57 | Goodput vs throughput | The configuration with the highest throughput can deliver the fewest requests inside the SLO. | notes/inference-engineering/day-57/day-57.md | planned | deferred |
| 58 | The knee of the latency-throughput curve | Batch size moves you along one curve. Past the knee, latency climbs for almost no extra throughput. | notes/inference-engineering/day-58/day-58.md | planned | deferred |
| 59 | Dollars per million tokens | $2 per GPU-hour at 2,500 tok/s ≈ $0.22 per million. Input tokens are cheaper because prefill is compute-bound. | notes/inference-engineering/day-59/day-59.md | planned | deferred |
| 60 | Cache-aware routing | Sending shared prefixes to the replica that holds them in its radix tree fights with load balancing. | notes/inference-engineering/day-60/day-60.md | planned | deferred |
| 61 | What a 128k prompt really costs | Attention overtakes the MLP in prefill FLOPs, and one request's KV fills half a GPU. | notes/inference-engineering/day-61/day-61.md | planned | deferred |
| 62 | Four numbers to alert on | KV utilisation, queue depth, preemption rate and prefix hit rate predict trouble before latency does. | notes/inference-engineering/day-62/day-62.md | planned | deferred |
| 63 | A request's full journey | Every mechanism in the series, in the order a single request meets it. | notes/inference-engineering/day-63/day-63.md | planned | deferred |

Weekly post: posts/week-09-<slug>/post.md, planned.
