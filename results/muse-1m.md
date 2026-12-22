# Muse Glimmer — 1,048,576-token retrieval

**Run:** December 21, 2026 EST. One cold request followed by one identical prompt on the same live server, with no unrelated inference between them.

**Engine:** Betelgeuse v0.10.1, embedded revision 2e978aa; Glimmer `da2` mode; mixed DFlash-2 draft; INT8 BasinKV; one slot. Configured context = 1,056,768 positions, trained context reported by /v1/models = 1,048,576. Target FQ4_G256 MT12. Hardware: [pre-upgrade R720](../hardware.md).

[Model package](https://huggingface.co/Betelgeuse-AI/Muse-Glimmer-1.5-30B-Betelgeuse-GGUF) · [launch guide](../build/betelgeuse-r720.md) · [reproduction script](../scripts/benchmark-context.py)

## Measurements

| Metric | Cold | Cached |
| --- | ---: | ---: |
| prompt_n | 1048576 | 0 |
| cache_n | 0 | 1048576 |
| prompt_ms | 1299705.565 | 966.642 |
| prompt_per_second | 806.779649 | 0 (no newly evaluated tokens) |
| predicted_n | 250 | 179 |
| predicted_ms | 18596.912 | 12845.229 |
| predicted_per_second | 13.389320 | 13.857285 |
| draft_n | 491 | 347 |
| draft_n_accepted | 197 | 142 |
| Client wall (seconds) | 1319.47 | 14.66 |
| Final answer passkeys | 3/3 | 3/3 |
| Identical output token sequence | — | False |

Cold wall time: 21 minutes 59.47 seconds. The repeat used 100% of the input cache and completed in 14.66 seconds (~90× shorter wall time for this pair, with a different number of generated tokens). The 966.642 ms prompt statistic is **not** a measured time to first visible token. Draft acceptances were 40.1% cold and 40.9% warm.

## Retrieval evidence

A synthetic prompt of numbered scheduler records was tokenized and trimmed to exactly 1,048,576 input tokens. Three labeled synthetic numeric passkeys were inserted at separated token offsets (approximately 15%, 50%, and 85%). The final question requested all three values. Both observed completions ended with this final user-channel answer:

```text
ALPHA: 724913
BRAVO: 381642
CHARLIE: 905274
```

Both terminal checks printed ALPHA PASS, BRAVO PASS, CHARLIE PASS. The second printed Full cache: True and Identical output: False. Raw generated reasoning differed. The full input reuse did not imply token-identical output.

## Launch profile

```bash
./build/bin/bel-server \
  -m "$MODEL_DIR/Muse-Glimmer-1.5-30B-FQ4-G256.gguf" \
  --glimmer-mode da2 \
  --glimmer-draft "$MODEL_DIR/drafts/Muse-Glimmer-DFlash-mix.gguf" \
  --load-mode none --glimmer-basin 8 \
  -c 1056768 --parallel 1 --host 127.0.0.1 --port 18084 \
  -a Muse-Glimmer-1.5-30B --temp 0 --reasoning-effort low
```

## Scope

The test establishes successful population and exact-prompt reuse at this input length, with three correct final-answer retrievals, on the reported hardware. It does not establish broad long-context accuracy or quality on real applications. This was a single synthetic pair, not a repeated statistical study. Peak VRAM, sustained PCIe generation, exact first-visible-token latency and total energy were not captured. The test was supervised with substantial cooling demand. Results were transcribed from the operator's terminal output.
