# Patriot Nemotron Cascade 3 30B A3B — 60,000 populated tokens

December 22, 2026 EST, [single-Xeon R720 / RTX 3060](../hardware.md), Betelgeuse v0.10.1, [Patriot IQ4_NL](https://huggingface.co/PatriotOSS/Patriot-Nemotron-Cascade-3-30B-A3B-GGUF/blob/main/Patriot-Nemotron-Cascade-3-30B-A3B-IQ4_NL.gguf), mmap on, 65,536 context, first 28 layers CPU-MoE placement, -ngl 99, one slot, FlashAttention, batch 256, ubatch 128, f16/f16 KV. No speculative decoding. Server model-loaded log timestamp 4.496818 s (not measured from a cold filesystem).

## Results

| Metric | Cold | Identical input repeat |
| --- | ---: | ---: |
| prompt_n | 60,000 | 4 |
| cache_n | 0 | 59,996 |
| prompt_ms | 761258.7 | 152.605 |
| prompt_per_second | 78.816833 | 26.211461 (4 new tokens) |
| predicted_n | 256 | 256 |
| predicted_ms | 9013.19 | 8988.521 |
| predicted_per_second | 28.291870 | 28.369517 |
| Client wall seconds | 770.38 | 9.19 |
| All three codes present | Yes | Yes |

Cold prefill was 12m 41.26s; total wall time 12m 50.38s. The repeat reused 99.9933% of the input, reducing end-to-end time by about 83.8x. Cache count and new prompt count are server-reported. No independent token-sequence equality test was performed, though the displayed texts agreed. Warm prompt time is not first-visible-token latency.

## Method and observed output

Raw /completion endpoint, no chat template, temperature zero, n_predict=256, cache_prompt=true, return_tokens=true. Tokenized synthetic numbered scheduler records without special tokens, sliced to exactly 60,000 tokens. Three synthetic passkeys at 15%, 50% and 85% token offsets: ALPHA 724913, BRAVO 381642, CHARLIE 905274. The suffix asks for three exact labeled numbers. Both cold and repeated completions began:

```text
The exact ALPHA, BRAVO and CHARLIE passkeys are 724913, 381642, and 905274.
```

All three codes matched on both requests. The model then repeated the question and answer until reaching the generation cap; it did not strictly follow the instruction to return only three labels. This raw completion demonstrates retrieval and cache reuse, not well-terminated chat behavior or broad long-context quality.

## Launch configuration

```bash
./build/bin/bel-server \
  -m "$MODEL_DIR/Patriot-Nemotron-Cascade-3-30B-A3B-IQ4_NL.gguf" \
  -ngl 99 --n-cpu-moe 28 -c 65536 -np 1 \
  -fa on -b 256 -ub 128 --host 127.0.0.1 --port 18084 -a Patriot
```

Post-test snapshot: 10,395 / 12,288 MiB VRAM (1,893 MiB remaining), 62°C GPU, 58 W at snapshot, 70 GiB host RAM available. These are not peak or average metrics.

## Interpretation

Compared with our [Muse 250K result](muse-250k.md), Patriot's measured cold prefill rate is much lower, but tests use different model architectures, engines' runtime paths, tokenizers, batching and context sizes. This is not a controlled engine comparison. Patriot's full long-context prefill is a practical bottleneck for agents when the prefix changes or the model switches. Consider testing batch/ubatch and expert placement independently; verify a larger prompt and correct tool handling before production use. The [8K sweep](patriot-8k.md) remains the short-context reference.
