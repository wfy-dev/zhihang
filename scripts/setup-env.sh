#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"

TEMPLATES=(
  ".env.example"
  "apps/api-gateway/.env.example"
  "apps/web-jobseeker/.env.example"
  "apps/web-hr/.env.example"
  "algorithms/recommendation/job/.env.example"
  "algorithms/recommendation/interview-exp/.env.example"
  "algorithms/recommendation/learning/.env.example"
  "algorithms/recommendation/company/.env.example"
  "algorithms/recommendation/similar-user/.env.example"
  "algorithms/agents/interviewer/.env.example"
  "algorithms/agents/diagnosis/.env.example"
  "algorithms/agents/planner/.env.example"
  "algorithms/agents/orchestrator/.env.example"
)

echo "== 初始化 .env 文件（仅在缺失时创建） =="
for rel in "${TEMPLATES[@]}"; do
  example_path="$ROOT_DIR/$rel"
  target_path="${example_path%.example}"
  if [ -f "$example_path" ]; then
    if [ -f "$target_path" ]; then
      echo "⏭️  已存在：${target_path#$ROOT_DIR/}"
    else
      cp "$example_path" "$target_path"
      echo "✅ 已创建：${target_path#$ROOT_DIR/}"
    fi
  fi
done

echo ""
echo "请按本机环境手动补全各 .env 中的密码、API 地址与密钥。"
