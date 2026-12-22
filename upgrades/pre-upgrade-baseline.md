# Pre-upgrade baseline and next tests

The [hardware inventory](../hardware.md) and the [December 21 results](../README.md#benchmark-index) capture performance on one Xeon E5-2643 and the RTX 3060 in the current x8 slot, before dual-CPU and airflow changes. Preserve these results; append new dated runs instead of replacing them.

Retest after the upgrade:

- Record CPU models, NUMA layout, populated memory channels, configured RAM speed and observed under-load PCIe link speed/width.
- Rebuild on the new CPUs; record source revision, actual CMake cache, driver/CUDA versions and artifact hashes. Keep original comparison build intact.
- Repeat the same Muse 250K and 1M synthetic prompts with the same draft/profile, temperature and output caps. Run several matched cold/warm pairs; capture per-trial wall/prefill/decode, GPU VRAM peak, temperatures, clock/power and system RAM. Report full-answer retrieval and token equality separately.
- Repeat Swift four-case test only with the same model weights, build settings and verified cache conditions. Retain cold regressions as well as warm improvements.
- Run the same tool-call and code-generation fixtures, distinguish syntax review from runtime correctness, and compare realistic coding tasks separately from synthetic throughput.
- Add the Patriot Nemotron Cascade variant after download and verified engine compatibility. No Patriot measurements have been recorded yet.
- Compare matched SSD and HDD load times only if both storage conditions are controlled; checkpoint filesystem cache state.

Do not infer thermal or performance benefits of the new hardware before measuring them. Keep one inference workload active during single-GPU benchmarks.
