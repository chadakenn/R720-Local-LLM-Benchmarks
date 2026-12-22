# Muse Glimmer — 250,000-token retrieval

December 21, 2026 EST. Betelgeuse v0.10.1, Glimmer agent profile with mix draft, configured context 262,144, one slot, temperature zero, low reasoning effort. One fresh request and identical prompt repeat. See [hardware](../hardware.md) and [1M method](muse-1m.md).

| Metric | Cold | Cached |
| --- | ---: | ---: |
| prompt_n | 250000 | 0 |
| cache_n | 0 | 250000 |
| prompt_ms | 324949.518 | 284.523 |
| prompt_per_second | 769.350272 | 0 (no new prompt tokens) |
| predicted_n | 128 | 128 |
| predicted_ms | 6888.197 | 6220.166 |
| predicted_per_second | 18.437336 | 20.417462 |
| draft_n | 286 | 272 |
| draft_n_accepted | 102 | 104 |
| Client wall (seconds) | 332.08 | 6.75 |
| All three passkeys in raw output | Yes | Yes |
| Completed final answer | Not established | Not established |
| Identical output tokens | — | False |

The repeat used all 250,000 input tokens from cache (about 49× shorter wall time). The 128-token output budget truncated both generations while still in the reasoning channel; all three values were present in text, but this is **not a completed final-answer pass**. The million-token test subsequently allowed more output and produced the correct final answer in both conditions.

Post-test snapshot at 19:42 EST: 11,751 MiB VRAM used / 12,288 MiB total, GPU 42°C after workload, 66 GiB available system RAM. These are snapshots, not peak measurements. No claim of token-level exactness.
