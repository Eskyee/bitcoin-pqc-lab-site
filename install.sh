#!/bin/bash
set -euo pipefail
export HOME=/root
export PATH="$HOME/.cargo/bin:$HOME/.local/bin:$PATH"
cd "$(dirname "$0")"
# Rust (prebuilt image likely has it; install only if missing)
if ! command -v rustc >/dev/null 2>&1; then
  curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y -t wasm32-unknown-unknown --profile minimal
  export PATH="$HOME/.cargo/bin:$PATH"
else
  rustup target add wasm32-unknown-unknown || true
fi
# Trunk prebuilt binary (no cargo compile on Vercel)
if ! command -v trunk >/dev/null 2>&1; then
  mkdir -p "$HOME/.local/bin"
  curl -L --fail -o /tmp/trunk.tar.gz "https://github.com/trunk-rs/trunk/releases/download/v0.22.2/trunk-x86_64-unknown-linux-gnu.tar.gz"
  tar -xzf /tmp/trunk.tar.gz -C /tmp trunk || tar -xzf /tmp/trunk.tar.gz -C /tmp
  BIN=$(find /tmp -maxdepth 2 -name trunk -type f | head -1)
  cp "$BIN" "$HOME/.local/bin/trunk"; chmod +x "$HOME/.local/bin/trunk"
  export PATH="$HOME/.local/bin:$PATH"
fi
echo "rustc: $(rustc --version)  trunk: $(trunk --version)"
trunk build
rm -rf dist/content
cp -R content dist/content
echo "dist ready: $(find dist -type f | wc -l) files"
