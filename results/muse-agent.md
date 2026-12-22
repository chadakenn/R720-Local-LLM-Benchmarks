# Muse Glimmer — short workloads and agent validation

December 21, 2026 EST, same R720 and RTX 3060.

## Official upstream validator

[Upstream script](https://github.com/Betelgeuse-AI/Betelgeuse/blob/v0.10.1/scripts/glimmer/validate_server.py).

At 64K context with agent profile and mix draft, a first `--agent --tokens 64 --long` invocation produced the following timing results with reasoning disabled:

| Fixture | Result |
| --- | ---: |
| Short code | 48.86 emitted tok/s |
| Short math | 24.77 tok/s |
| Short QA | 35.34 tok/s |
| Three-domain aggregate | 34.19 tok/s |
| Short prose | 9.22 tok/s |
| 2,040-token code prompt prefill | 757.47 tok/s |
| Exact repeat (2,040 tokens cached) | 0.532 s wall |
| 32,768-token passkey cold prefill | 801.82 tok/s |
| 32,768-token passkey cold wall | 42.177 s |
| 32,768-token exact-repeat wall | 1.349 s |

The 32K passkey and exact-repeat token equality checks completed. Live continuation, branch and disconnect recovery checks passed, but the run ended with KeyError: reasoning_content during HTTP validation because reasoning was disabled. This was not an overall validation pass.

After using low reasoning effort, the short official `--agent --tokens 64` invocation completed with "Glimmer live continuation, branch and disconnect checks passed" and "Glimmer HTTP checks passed". The script includes tool-call argument and streaming/non-streaming checks.

| Fixture | Emitted tok/s |
| --- | ---: |
| Short code | 47.24 |
| Math | 24.80 |
| QA | 35.30 |
| Three-domain aggregate | 33.93 |
| Prose | 9.26 |
| 2,040-token code fixture cold | 59.44 |
| Repeated 2,040-token code fixture | 60.41 |

These are short synthetic fixtures, not general code-quality scores.

## Longer code-generation sample

Prompt: "Write a complete Python script to monitor CPU temperature, GPU temperature, RAM usage and disk space with logging and configurable warning thresholds."

Non-streaming OpenAI-compatible request, max_tokens=1024, temperature=0, reasoning disabled, agent mode with mix draft, 181 prompt tokens.

| Configuration | Prompt tok/s | Generation tok/s | Wall |
| --- | ---: | ---: | ---: |
| Initial mapping | 235.06 | 17.05 | 60.83 s |
| Load mode none | 273.38 | 17.20 | 60.16 s |

Each produced 1,024 output tokens, 2,476 proposed draft tokens, 788 accepted. Both outputs were truncated by the generation cap; neither was executed or validated as a complete working program. In a separate base-mode attempt without a draft, the client timed out after 300 seconds (server logged 918 emitted tokens in about 300.57 seconds). These single runs indicate large workload- and configuration-dependent speed differences, not a statistically controlled comparison.
