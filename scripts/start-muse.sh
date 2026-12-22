#!/usr/bin/env bash
# Start one isolated, loopback-only Muse test server. Does not stop other services.
set -euo pipefail
case "${1:-}" in
  256k) mode=agent; ctx=262144 ;;
  1m) mode=da2; ctx=1056768 ;;
  *) echo "Usage: BEL_SERVER=/path/to/bel-server MODEL_DIR=/path/to/models bash $0 {256k|1m}" >&2; exit 2 ;;
esac
: "${BEL_SERVER:?Set BEL_SERVER to the locally compiled bel-server}"
: "${MODEL_DIR:?Set MODEL_DIR to the Betelgeuse Muse model directory}"
port="${PORT:-18084}"
[[ "$port" =~ ^[1-9][0-9]{0,4}$ ]] && (( port <= 65535 )) || { echo "Invalid port" >&2; exit 2; }
[[ "$port" != 18083 ]] || { echo "Refusing known production port 18083" >&2; exit 2; }
target="$MODEL_DIR/Muse-Glimmer-1.5-30B-FQ4-G256.gguf"
draft="$MODEL_DIR/drafts/Muse-Glimmer-DFlash-mix.gguf"
[[ -x "$BEL_SERVER" && -r "$target" && -r "$draft" ]] || { echo "Missing binary or GGUF" >&2; exit 1; }
command -v nvidia-smi >/dev/null
gpu_procs=$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)
[[ -z "$gpu_procs" ]] || { echo "GPU compute process already running; stop competing workloads yourself before testing." >&2; exit 1; }
# Not an atomic GPU lock. Do not dispatch other workloads during the run.
echo "Starting supervised $mode profile ($ctx positions) on loopback port $port" >&2
exec "$BEL_SERVER" -m "$target" --glimmer-mode "$mode" \
  --glimmer-draft "$draft" --load-mode none --glimmer-basin 8 \
  -c "$ctx" --parallel 1 --host 127.0.0.1 --port "$port" \
  -a Muse-Glimmer-1.5-30B --temp 0 --reasoning-effort low
