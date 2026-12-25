#!/usr/bin/env bash
# 将仓库内的 Meryu 主题与设计系统 Skill 部署到本机。
# 用法: ./scripts/install.sh [--all|--antigravity|--tern|--tern-preview|--vscode|--skill]
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MODE="${1:---all}"
VSCODE_CLI="${VSCODE_CLI:-code}"

install_antigravity() {
    local target="${AGY_PLUGIN_DIR:-$HOME/.gemini/config/plugins/meryu}"
    if ! command -v rsync >/dev/null 2>&1; then
        echo "错误: 需要 rsync 才能安全同步 Antigravity 插件目录" >&2
        exit 1
    fi
    mkdir -p "$target"
    rsync -a --delete \
        --exclude='__pycache__/' \
        --exclude='*.pyc' \
        "$REPO_DIR/antigravity/" "$target/"
    echo "==> 已同步 Antigravity 主题到 $target"
}

install_tern() {
    if ! command -v tern >/dev/null 2>&1; then
        echo "错误: 未找到 tern 命令" >&2
        exit 1
    fi
    local tern_config="${TERN_CONFIG_DIR:-${XDG_CONFIG_HOME:-$HOME/.config}/tern}"
    local plugin_id="meryu${1:-}"
    local path_file="$tern_config/plugins/$plugin_id.path"
    local src="$REPO_DIR/tern${1:-}"

    if [[ -f "$path_file" ]]; then
        local current
        current="$(tr -d '\r\n' < "$path_file")"
        if [[ "$current" == "$src" ]]; then
            tern plugin reload "$plugin_id"
            echo "==> Tern 主题已链接到 $src，已触发重载"
            return
        fi
        echo "    解除旧链接: $current"
        tern plugin unlink "$plugin_id"
    fi
    tern plugin link "$src"
    echo "==> 已链接 Tern 主题到 $src"
}

install_vscode() {
    if ! command -v "$VSCODE_CLI" >/dev/null 2>&1; then
        echo "错误: 未找到 $VSCODE_CLI 命令，可设置 VSCODE_CLI 指向 VS Code 命令行工具" >&2
        exit 1
    fi
    uv run --no-project python "$REPO_DIR/vscode/scripts/package.py"
    "$VSCODE_CLI" --install-extension "$REPO_DIR/vscode/meryu.vsix" --force
}

install_skill() {
    local target="${AGY_SKILL_DIR:-$HOME/.gemini/config/skills/meryu-aesthetic}"
    if ! command -v rsync >/dev/null 2>&1; then
        echo "错误: 需要 rsync 才能安全同步 Skill 目录" >&2
        exit 1
    fi
    mkdir -p "$target"
    rsync -a --delete "$REPO_DIR/.agents/skills/meryu-aesthetic/" "$REPO_DIR/palette.json" "$target/"
    echo "==> 已同步 Meryu 设计系统 Skill 到 $target"
}

case "$MODE" in
    --all)
        install_antigravity
        install_tern
        install_skill
        if command -v "$VSCODE_CLI" >/dev/null 2>&1; then
            install_vscode
        else
            echo "    未找到 $VSCODE_CLI，跳过 VS Code 主题" >&2
        fi
        ;;
    --antigravity)
        install_antigravity
        ;;
    --tern)
        install_tern
        ;;
    --tern-preview)
        install_tern -preview
        ;;
    --vscode)
        install_vscode
        ;;
    --skill)
        install_skill
        ;;
    *)
        echo "用法: $0 [--all|--antigravity|--tern|--tern-preview|--vscode|--skill]" >&2
        exit 2
        ;;
esac
