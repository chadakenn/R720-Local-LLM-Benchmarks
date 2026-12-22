# Swift Qwen4 35B A3B — 64K checkpoint experiment

December 21, 2026 EST. [Swift IQ4_XS model](https://huggingface.co/ukisai/Swift-Qwen4-35B-A3B-GGUF/tree/main/IQ4_XS), two files (target + PLE), Betelgeuse v0.10.0 native builds. This is a separate experiment from Muse v0.10.1. The candidate was not production approved or deployed.

## Frozen build identity

| Baseline server implementation SHA-256 | Candidate server implementation SHA-256 |
| --- | --- |
| 22f9bc09230c1fa985f2f708965fb325fe58bd89c48cbe9f74635ae74f2fd006 | 4f3fae109214214b700608adfb210ac804ecbb606a9e2e7416ee6dff8183d52a |

These are hashes of libllama-server-impl.so, not all artifacts or source commits. The patch itself is not distributed here.

Both frozen builds used identical launch settings: one slot, 65,536 context, GPU layers 99, FlashAttention on, batch and ubatch 512, q4_0 K/V cache, 32 CPU MoE layers, per_layer_token_embd.weight on CPU, 4096 MiB MoE cache, 8192 MiB RAM prompt cache, load-mode none, lazy-mode off, prefill min/ubatch 4096, reasoning budget 512, low reasoning effort, no warmup, fit off. No speculative mode. Identical four-case prompt sequence: cold A, slightly modified cached A, different conversation B, then return to A.

## Five matched manual pairs

Reported first-visible latency (seconds); AB/BA alternating suite order.

| Pair | Build | Cold A | Cached A | Different B | Return A |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | Baseline | 20.94 | 8.09 | 22.87 | 1.36 |
| 1 | Candidate | 23.74 | 1.26 | 22.84 | 1.27 |
| 2 | Baseline | 21.10 | 8.14 | 23.10 | 1.56 |
| 2 | Candidate | 23.78 | 1.27 | 22.87 | 1.27 |
| 3 | Baseline | 21.00 | 8.13 | 22.87 | 1.55 |
| 3 | Candidate | 23.97 | 1.28 | 22.83 | 1.27 |
| 4 | Baseline | 21.11 | 8.13 | 22.96 | 1.36 |
| 4 | Candidate | 23.64 | 1.29 | 22.95 | 1.27 |
| 5 | Baseline | 20.94 | 8.14 | 22.91 | 1.37 |
| 5 | Candidate | 23.99 | 1.25 | 22.87 | 1.30 |
| **Median** | **Baseline** | **21.00** | **8.13** | **22.91** | **1.37** |
| **Median** | **Candidate** | **23.78** | **1.27** | **22.87** | **1.27** |

Median cached A latency improved about 84.4% (6.4×), and actual prefill tokens dropped from 4096 to 516. Cold A latency **increased about 13.2%**. Different B was broadly unchanged. Return A improved modestly. Among the eight later runs the maximum observed GPU temperature was 74.38°C.

Candidate diagnostic: 27,031-token prompt, raw matching prefix 27,023, selected checkpoint 26,515, replay 508 + 8 new tokens = 516 processed. On return to A, 512 tokens were processed. These observations suggest the checkpoint change is useful on the targeted cache path but show a material cold-path regression.

## Verdict and limitations

Not production-ready on the strength of these timings alone; broader long-context, tool-call, cache correctness and independent validation gates were not established by this manual benchmark. This experiment did not certify generated-code runtime correctness. Do not mistake a faster cached request for an overall improvement on all workloads.
