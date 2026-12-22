# Patriot Nemotron Cascade 3 30B A3B — 8K coding benchmark

December 22, 2026 EST. Same [pre-upgrade R720](../hardware.md) with one non-AVX2 Xeon E5-2643 and RTX 3060 12 GB. Betelgeuse v0.10.1 (native SM86 build). The existing engine loaded and generated from the model without another compile or a model-specific patch.

- [Patriot IQ4_NL model](https://huggingface.co/PatriotOSS/Patriot-Nemotron-Cascade-3-30B-A3B-GGUF/blob/main/Patriot-Nemotron-Cascade-3-30B-A3B-IQ4_NL.gguf) (local file reported 18 GiB by du; upstream checksum not checked in these records)
- [Original NVIDIA model](https://huggingface.co/nvidia/Nemotron-Labs-Cascade-3-30B-A3B)
- [Betelgeuse build guide](../build/betelgeuse-r720.md)

## Matched user prompt

```text
Write a complete Python script to monitor CPU temperature, GPU temperature, RAM usage and disk space with logging and configurable warning thresholds.
```

OpenAI-compatible chat endpoint, 42 prompt tokens, max_tokens=1024, temperature=0, chat_template_kwargs.enable_thinking=false, nonstreaming. Each run was one request after loading the configuration (no prompt cache hits). All reached the output cap with finish_reason=length. No speculative draft was configured.

## Measured results

| Setting | CPU-MoE first 36 layers | CPU-MoE first 30 layers | CPU-MoE first 24 layers |
| --- | ---: | ---: | ---: |
| Load mode | Default (mmap) | none | Default (mmap) |
| Server-reported model loaded, s | 3.870 | Not recorded | 4.475 |
| Prompt tokens | 42 | 42 | 42 |
| Prompt ms | 1872.410 | 1645.510 | 1255.022 |
| Prompt tok/s | 22.43 | 25.52 | 33.47 |
| Output tokens | 1024 | 1024 | 1024 |
| Generation ms | 40197.351 | 36425.713 | 30635.512 |
| Generation tok/s | 25.45 | 28.08 | 33.39 |
| Client wall seconds | 42.12 | 38.12 | 31.95 |
| GPU VRAM snapshot (MiB) | 7987 | 9375 | 11411 |
| GPU temp snapshot (°C) | 48 | 55 | 58 |
| Available host RAM (GiB) | 70 | 61 | 70 |

The 24-layer configuration improved measured generation throughput by 31.2% relative to the initial 36-layer configuration and reduced wall time by 24.1% for the same output-token count. It used 11,411 of 12,288 MiB after the test, leaving 877 MiB at that snapshot. The 24-layer server printed a fit warning but completed model loading and inference successfully.

The startup numbers are internal server log elapsed times, not timing from a filesystem-cold boot. Model weights can be mapped lazily and the OS page cache may remain warm. GPU temperature, power, VRAM and host memory were sampled after inference, not peak or sustained measurements.

The middle configuration changed both offloading and load mode; it is not an isolated mmap comparison. No repeated statistics are available yet.

## Best measured short-context launch

Stop any other inference servers before running this test. Use a single GPU process and supervise temperatures.

```bash
./build/bin/bel-server \
  -m "$MODEL_DIR/Patriot-Nemotron-Cascade-3-30B-A3B-IQ4_NL.gguf" \
  -ngl 99 --n-cpu-moe 24 -c 8192 -np 1 \
  -fa on -b 256 -ub 128 --host 127.0.0.1 --port 18084 \
  -a Patriot
```

The value 24 refers to the first N model layers eligible for expert-weight CPU placement, not 24 whole MoE layers. Leave additional VRAM margin for longer context tests. The observed short-context fit is not a guarantee of stable long-context operation.

## Comparison and quality caveats

The [Muse agent example](muse-agent.md) used the same text prompt and 1,024-token output cap, but its tokenizer, runtime profile and draft differ. It measured 17.20 tok/s (60.16 s wall). Patriot's fastest run measured 33.39 tok/s (31.95 s wall). These single-sample figures are not equivalent semantic-work or coding-quality scores.

The earlier Patriot outputs were truncated and contained mistakes, including monitoring CPU utilization rather than CPU temperature and incorrect disk/NVML code. The last output included a complete-looking Python code block but the surrounding response was truncated and the code has not been executed or functionally verified. No comparative coding-quality conclusion is warranted.

Next: matched mmap vs load-mode none at one offload setting, [60K retrieval test completed](patriot-64k.md); more headroom and correctness/tool-call tests remain.
