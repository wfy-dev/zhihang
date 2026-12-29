#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"

echo "== 职航项目 Bootstrap 开始 =="
echo "仓库路径：$ROOT_DIR"
echo ""

echo "[1/3] 运行环境检查"
bash "$ROOT_DIR/scripts/doctor.sh" || true

echo ""
echo "[2/3] 初始化 .env 文件"
bash "$ROOT_DIR/scripts/setup-env.sh"

echo ""
echo "[3/3] 输出下一步建议"
cat <<'EOF'
下一步建议：
1) 前端模块使用 pnpm 安装依赖（统一包管理器）
2) Python 模块创建虚拟环境后安装依赖
3) 阅读 docs/operations/环境与依赖说明.md
4) 将本机私密配置填入各模块 .env（不要提交 .env）
EOF
