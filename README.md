# R720 Local LLM Benchmarks

Running local language models on a Dell PowerEdge R720 with a single NVIDIA RTX 3060 12 GB. This is a community benchmark log, not an official engine release or a record claim.

## Highlight: 1,048,576 input tokens on a 12 GB RTX 3060

On December 21, 2026 (US Eastern time), Muse Glimmer 1.5 30B ran under Betelgeuse v0.10.1 with an INT8 BasinKV cold tier and a DFlash-2 mixed draft. It retrieved three synthetic passkeys spread through a 1,048,576-token input, then repeated the request with the complete input cached.

| Measurement | Cold request | Exact repeat |
| --- | ---: | ---: |
| Input tokens newly evaluated | 1,048,576 | 0 |
| Cached input tokens | 0 | 1,048,576 |
| Server-reported prompt time | 1,299.706 s | 0.967 s |
| Prompt throughput | 806.78 tok/s | — |
| Generated tokens | 250 | 179 |
| Generation throughput | 13.39 tok/s | 13.86 tok/s |
| Total client wall time | 1,319.47 s | 14.66 s |
| Correct passkeys in final answer | 3/3 | 3/3 |

Reusing the same input reduced **end-to-end wall time by about 90×** in this single pair. The token sequences differed; the requested final answer matched. This is a synthetic retrieval smoke test, not evidence of universal million-token reasoning quality, bit-exact cache equivalence, or first-token latency. Full-context mode is an existing Betelgeuse feature; this report exercises it on older server hardware.

## Benchmark index

| Test | Result |
| --- | --- |
| [Muse — 1M context](results/muse-1m.md) | 3/3 final-answer passkeys, full prompt reuse |
| [Muse — 250K context](results/muse-250k.md) | 769.35 tok/s cold prefill, 250,000 cached tokens on repeat; all keys present in generated text, final response truncated |
| [Muse — short/agent tests](results/muse-agent.md) | Short repeated code fixture ~60 tok/s; 17.20 tok/s on 1,024-token coding sample |
| [Swift — 64K and checkpoint experiment](results/swift-64k.md) | Five matched manual pairs: median repeated-A first-visible latency 8.13 s → 1.27 s; cold A regressed |
| [Patriot — 8K coding and offload tuning](results/patriot-8k.md) | 33.39 tok/s with mmap, 4.47 s model-loaded log, 11,411 MiB post-test VRAM |
| [Patriot — 60K retrieval](results/patriot-64k.md) | 78.82 tok/s cold prefill; 59,996/60,000 input tokens cached on repeat; all three codes found |
| [Hardware and cooling](hardware.md) | Pre-upgrade single CPU, PCIe x8, SATA SSD |
| [Build Betelgeuse on a non-AVX2 Xeon](build/betelgeuse-r720.md) | CUDA 13.0, SM86, pinned BasinKV |
| [Upgrade baseline](upgrades/pre-upgrade-baseline.md) | What to retest after CPU/PCIe/cooling changes |
| [Machine-readable measurements](results/context-timings.csv) | Two request pairs, transcribed from terminal output |

## Reproduce

1. Follow the [source build guide](build/betelgeuse-r720.md) and download the specific target and draft models. No model weights or compiled libraries are hosted here.
2. With the GPU idle and sufficient RAM, start the server using [start-muse.sh](scripts/start-muse.sh) in a separate terminal and supervise temperatures.
3. Use the [context benchmark](scripts/benchmark-context.py). This is a documented reconstruction of the interactive test, not an archived byte-for-byte copy.
4. Do not run concurrent requests during a cold/warm pair. Restart the test server for a clean cold run.

```bash
BEL_SERVER=/path/to/Betelgeuse/build/bin/bel-server \
MODEL_DIR=/path/to/Muse-Glimmer bash scripts/start-muse.sh 1m
# In another terminal; explicit opt-in to a long GPU workload:
python3 scripts/benchmark-context.py --tokens 1048576 --allow-benchmark --output run-1m.json
```

For 250K, start with the `256k` profile and use `--tokens 250000`.

## Upstream projects and model links

- [Betelgeuse source](https://github.com/Betelgeuse-AI/Betelgeuse) · [v0.10.1](https://github.com/Betelgeuse-AI/Betelgeuse/releases/tag/v0.10.1) · [Glimmer server docs](https://github.com/Betelgeuse-AI/Betelgeuse/blob/v0.10.1/docs/glimmer-server.md) · [official validator](https://github.com/Betelgeuse-AI/Betelgeuse/blob/v0.10.1/scripts/glimmer/validate_server.py)
- [BasinKV](https://github.com/zellige-ai/basinkv) · [required pinned revision](https://github.com/zellige-ai/basinkv/commit/b57cbb9e32d259c71356d2ab4ae47db08f2a8854)
- [llama.cpp / ggml](https://github.com/ggml-org/llama.cpp)
- [Meta Muse Glimmer 1.5 30B](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B) · [Betelgeuse GGUF package](https://huggingface.co/Betelgeuse-AI/Muse-Glimmer-1.5-30B-Betelgeuse-GGUF) · [target GGUF](https://huggingface.co/Betelgeuse-AI/Muse-Glimmer-1.5-30B-Betelgeuse-GGUF/blob/main/Muse-Glimmer-1.5-30B-FQ4-G256.gguf) · [mixed draft](https://huggingface.co/Betelgeuse-AI/Muse-Glimmer-1.5-30B-Betelgeuse-GGUF/blob/main/drafts/Muse-Glimmer-DFlash-mix.gguf)
- [Swift Qwen4 35B A3B GGUF](https://huggingface.co/ukisai/Swift-Qwen4-35B-A3B-GGUF/tree/main/IQ4_XS)
- [Hermes Agent](https://github.com/NousResearch/hermes-agent) · [Hermes Bot Mode](https://github.com/NousResearch/Hermes-Bot-Mode) (local workload context)

- [NVIDIA Nemotron Labs Cascade 3 30B A3B](https://huggingface.co/nvidia/Nemotron-Labs-Cascade-3-30B-A3B) · [Jpluethe GGUF](https://huggingface.co/Jpluethe/Nemotron-Labs-Cascade-3-30B-A3B-GGUF) · [Patriot IQ4_NL GGUF](https://huggingface.co/PatriotOSS/Patriot-Nemotron-Cascade-3-30B-A3B-GGUF/blob/main/Patriot-Nemotron-Cascade-3-30B-A3B-IQ4_NL.gguf)

### Further models considered, not benchmarked here yet

- [Unsloth Muse GGUF](https://huggingface.co/unsloth/Muse-Glimmer-1.5-30B-GGUF) · [AtomicChat Muse GGUF](https://huggingface.co/AtomicChat/Muse-Glimmer-1.5-30B-Uncensored-GGUF)

## Evidence and limitations

Results are transcribed from the operator's terminal records, not independently rerun for this repository. No standardized quality score or power-normalized comparison is claimed. Full-length GPU tests were supervised; the million-token run was thermally demanding. Software versions, draft settings and workloads differ across tests. The published helper scripts are newly prepared for reproduction. Upstream authors retain credit for their engines and models; consult their licenses and usage policies before downloading or redistributing them.

The reproduction helper passed Python syntax compilation, shell syntax checking, synthetic tokenizer tests for both input lengths, final-answer scoring checks, CSV count checks, and relative Markdown-link checks. It has not yet been rerun against the actual GPU with these exact published files.
