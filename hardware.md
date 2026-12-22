# Hardware — December 21, 2026, before upgrades

| Component | Recorded configuration |
| --- | --- |
| Server | Dell PowerEdge R720 |
| CPU | 1 × Intel Xeon E5-2643 (Sandy Bridge-EP), 4 cores / 8 threads, 3.30 GHz base |
| CPU instruction set | AVX; no AVX2 / FMA3 / BMI2 |
| GPU | NVIDIA GeForce RTX 3060, 12,288 MiB reported VRAM, SM86 |
| RAM | One 4 GB and eleven 8 GB DIMMs; 90 GiB usable; DDR3-1333 |
| PCIe | x8 negotiated with one CPU installed; Gen1 observed at idle, Gen3 capability; under-load generation not recorded |
| Model storage | Samsung PM87-series SATA SSD, 238.5 GiB device; ext4, 234 GiB filesystem |
| Archive storage | ZFS HDD pool; model copies retained |
| OS | Ubuntu 24.04 LTS, Linux x86-64 |
| GPU driver | 620.73.04 |
| CUDA compiler | 13.0.88; driver reports CUDA 13.5 |
| Host compiler | GCC 13.3.0 |
| Swap | 8 GiB + 24 GiB swap files (31 GiB displayed) |

Only one inference GPU process was allowed during the supervised runs. The normal agent gateway and model service were stopped for Muse testing. GPU VRAM usage is from nvidia-smi snapshots, not continuously recorded peaks. The 256K server was observed at 11,367 MiB after load and 11,751 MiB after the 250K test. The million-position server was observed at 11,501 MiB after load; full-run peak was not captured.

## Storage and cooling

The five Betelgeuse model files were copied to the SSD in 169 seconds (reported 269.38 MB/s). A checksum-based rsync dry run detected no differences against the existing archive. Swift reached /health in 71 seconds in one isolated SSD load test; no controlled matched HDD comparison was performed for that measurement.

A temporary airflow arrangement and chassis fan control were used. The million-token run was supervised with GPU readings around 81–83°C reported near sustained high load; ambient room temperature was about 73°F (23°C). These are observations, not recommended operating targets or guarantees. There is no complete log of GPU hotspot, memory temperature, all chassis sensors, or throttling throughout that run. Maintain working hardware-controlled cooling, monitor temperatures, and stop on abnormal readings or nearing hardware limits. Do not override thermal protections.

No hostnames, network addresses, storage serial numbers, or secrets are included in this public inventory.
