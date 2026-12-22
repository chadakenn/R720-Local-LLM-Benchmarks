# Build Betelgeuse v0.10.1 for the R720

The older single-socket R720 uses a Xeon E5-2643 without AVX2. On this hardware an earlier prebuilt v0.10.0 executable raised an illegal-instruction error. Building natively was successful. The v0.10.1 build reported:

```text
version: 0.10.1 (build 1, commit 2e978aa)
built with GNU 13.3.0 for Linux x86_64
```

The first v0.10.1 attempt compiled successfully but could not initialize Glimmer because BasinKV support was not enabled. The corrected rebuild completed and served the measured workload. This is a build-time dependency, not a model download issue.

## Prerequisites

- Linux x86-64, NVIDIA driver appropriate for CUDA 13, CUDA toolkit 13.0 (nvcc 13.0.88 in this test), supported host compiler (GCC 13.3.0 here).
- CMake, Git, C/C++ toolchain, common build dependencies. Ubuntu packages include `build-essential cmake git liburing-dev`; `libssl-dev` is optional for HTTPS. NCCL was not installed and was not needed for a single GPU.
- Idle RTX 3060 12 GB and sufficient host memory; see [upstream requirements](https://github.com/Betelgeuse-AI/Betelgeuse/blob/v0.10.1/docs/glimmer-server.md#hardware-requirements-and-model-download).

## Source build recipe

This recipe consolidates the successful native build settings and required BasinKV integration; it is not a byte-for-byte export of the original CMakeCache.txt. Use a separate checkout and avoid overwriting production. Check actual CPU flags before compiling on another host.

```bash
mkdir -p "$HOME/ai"
cd "$HOME/ai"
git clone --branch v0.10.1 https://github.com/Betelgeuse-AI/Betelgeuse.git betelgeuse-v0.10.1
git clone https://github.com/zellige-ai/basinkv.git basinkv
git -C basinkv checkout --detach b57cbb9e32d259c71356d2ab4ae47db08f2a8854

cd betelgeuse-v0.10.1
cmake -S . -B build \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_CUDA_COMPILER=/usr/local/cuda-13.0/bin/nvcc \
  -DCUDAToolkit_ROOT=/usr/local/cuda-13.0 \
  -DGGML_CUDA=ON \
  -DCMAKE_CUDA_ARCHITECTURES=86 \
  -DGGML_CUDA_FA=ON \
  -DGGML_CUDA_GRAPHS=ON \
  -DGGML_NATIVE=ON \
  -DGGML_AVX2=OFF -DGGML_FMA=OFF -DGGML_BMI2=OFF \
  -DLLAMA_BUILD_INKLING2_ENGINE=OFF \
  -DLLAMA_BUILD_SERVER=ON \
  -DLLAMA_BUILD_TESTS=OFF -DLLAMA_BUILD_EXAMPLES=OFF \
  -DLLAMA_BUILD_UI=OFF -DLLAMA_USE_PREBUILT_UI=OFF \
  -DBEL_GLIMMER_BASINKV="$HOME/ai/basinkv"

# Start conservatively unless the machine is dedicated to this build.
cmake --build build --target bel-server -j 4
./build/bin/bel-server --version
grep BEL_GLIMMER_BASINKV build/CMakeCache.txt
git rev-parse HEAD
git -C "$HOME/ai/basinkv" rev-parse HEAD
```

The original compile completed with inference services stopped. Eight host threads were available; choose concurrency for available RAM. A native binary is optimized for its build machine and not necessarily portable to another CPU. The tag was reported by git ls-remote as 1859999bee536aa59c0f4efb66b44de48d47f5e0; the binary's embedded source revision was 2e978aa. The pinned BasinKV checkout is required because upstream verifies the integration source hashes.

## Model download and verification

```bash
M="$HOME/models/Muse-Glimmer"
hf download Betelgeuse-AI/Muse-Glimmer-1.5-30B-Betelgeuse-GGUF \
  Muse-Glimmer-1.5-30B-FQ4-G256.gguf \
  drafts/Muse-Glimmer-DFlash-mix.gguf SHA256SUMS \
  --local-dir "$M"
cd "$M"
# Check the two selected files against their corresponding SHA256SUMS entries.
sha256sum Muse-Glimmer-1.5-30B-FQ4-G256.gguf drafts/Muse-Glimmer-DFlash-mix.gguf
cat SHA256SUMS
```

The test used those two GGUFs. The target was 14,381,453,504 bytes and the draft was about 1.1 GiB. Both had GGUF magic and SSD copies matched existing files. The original terminal records did not establish a match against upstream published SHA-256 values; perform that check on a new download.

## Run and verify

Use [start-muse.sh](../scripts/start-muse.sh) for either configuration. An HTTP health response only confirms readiness; test actual inference and tool behavior too.

```bash
# After starting the 256k profile:
curl -fsS http://127.0.0.1:18084/health
curl -fsS http://127.0.0.1:18084/v1/models
# From the Betelgeuse checkout:
python3 scripts/glimmer/validate_server.py --url http://127.0.0.1:18084 --agent --tokens 64
```

Reference: [upstream build and launch guide](https://github.com/Betelgeuse-AI/Betelgeuse/blob/v0.10.1/docs/glimmer-server.md). No upstream binaries or model files are redistributed here.
