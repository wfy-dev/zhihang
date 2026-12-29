#!/usr/bin/env bash

set -euo pipefail

echo "== 环境检查（doctor） =="

check_cmd() {
  local cmd="$1"
  if command -v "$cmd" >/dev/null 2>&1; then
    echo "✅ $cmd: $(command -v "$cmd")"
  else
    echo "❌ $cmd: 未安装或不在 PATH"
  fi
}

check_version() {
  local name="$1"
  local cmd="$2"
  if command -v "$cmd" >/dev/null 2>&1; then
    echo "   版本 -> $name: $($cmd --version 2>/dev/null | head -n 1 || true)"
  fi
}

check_cmd git
check_cmd node
check_cmd pnpm
check_cmd python3
check_cmd pip3
check_cmd java

check_version git git
check_version node node
check_version pnpm pnpm
check_version python3 python3
check_version pip3 pip3
check_version java java

echo ""
echo "建议版本：Node 20.x / pnpm 9.x / Python 3.11.x / JDK 17（如使用 Java）"
