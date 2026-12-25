#!/usr/bin/env bash
# 统一构建并校验 Meryu 主题。
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo "==> 构建 Antigravity 主题"
(cd "$REPO_DIR/antigravity" && uv run --no-project python scripts/build.py)
if command -v xmllint >/dev/null 2>&1; then
    xmllint --noout "$REPO_DIR"/antigravity/assets/*.svg
    echo "    SVG 校验通过"
else
    echo "    未找到 xmllint，跳过 SVG 校验" >&2
fi

echo "==> 构建 Tern 主题"
(cd "$REPO_DIR/tern" && uv run --no-project python scripts/build.py)

echo "==> 构建 VS Code 主题与安装包"
(cd "$REPO_DIR" && uv run --no-project python -m vscode.scripts.build)
uv run --no-project python "$REPO_DIR/vscode/scripts/package.py"

echo "==> 全部构建完成"
