#!/usr/bin/env bash
# ---------------------------------------------------------------
# Memory‑safe launch script for Ollma on a 4 GiB RTX‑3050 GPU
# ---------------------------------------------------------------

set -euo pipefail

# Activate virtual environment (adjust if different)
source .venv/bin/activate

# Clear any stray CUDA allocations
python - <<'PY'
import torch
torch.cuda.empty_cache()
print("[info] CUDA cache cleared")
PY

# Path to a 4‑bit quantized 7B checkpoint (update if needed)
export OLLMA_MODEL_PATH="${PWD}/models/llama-7b-4bit.pt"
export OLLMA_QUANT_BITS=4

# Reduce prompt and generation sizes to keep temporary buffers small
export OLLMA_MAX_INPUT_TOKENS=256   # max tokens read from prompt
export OLLMA_MAX_NEW_TOKENS=128    # max tokens generated per request

# OPTIONAL: force CPU fallback if GPU still OOM (uncomment the line below)
# export CUDA_VISIBLE_DEVICES=

# Start the Ollma server – replace with your actual launch command if different
echo "[info] Starting Ollma with 4‑bit quantized 7B model…"
exec ./run_ollma.sh "$@"

# ---------------------------------------------------------------
# Memory‑safe launch script for Ollma on a 4 GiB RTX‑3050 GPU
# ---------------------------------------------------------------

set -euo pipefail

# Activate virtual environment (adjust path if different)
if [ -f ".venv/bin/activate" ]; then
  source .venv/bin/activate
else
  echo "[error] Virtual environment not found at .venv" >&2
  exit 1
fi

# ---------------------------------------------------------------
# 1️⃣ Clear any stray CUDA allocations (helps after crashes)
python - <<'PY'
import torch
torch.cuda.empty_cache()
print("[info] CUDA cache cleared")
PY

# ---------------------------------------------------------------
# 2️⃣ Choose a quantized checkpoint (4‑bit, ~900 MiB VRAM)
# Update the path below to point to your actual model file.
export OLLMA_MODEL_PATH="${PWD}/models/llama-7b-4bit.pt"
export OLLMA_QUANT_BITS=4

# ---------------------------------------------------------------
# 3️⃣ Reduce context / generation size to keep temporary buffers small
export OLLMA_MAX_INPUT_TOKENS=256   # max tokens read from prompt
export OLLMA_MAX_NEW_TOKENS=128    # max tokens generated per request

# ---------------------------------------------------------------
# 4️⃣ OPTIONAL: Force CPU fallback if GPU still OOM (uncomment)
# export CUDA_VISIBLE_DEVICES=""

# ---------------------------------------------------------------
# 5️⃣ Start the Ollma server – replace with your actual launch command
# Example placeholder command; adjust as needed for your setup.
if command -v ollma >/dev/null 2>&1; then
  exec ollma --model "$OLLMA_MODEL_PATH" --quant "$OLLMA_QUANT_BITS"
else
  echo "[error] Ollma binary not found in PATH" >&2
  exit 1
fi
