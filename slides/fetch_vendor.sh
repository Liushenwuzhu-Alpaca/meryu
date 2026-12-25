#!/usr/bin/env bash
# 拉取固定版本的 Reveal.js、KaTeX 与 Cormorant Garamond 离线可变字体到 slides/vendor/。
# 用法: ./slides/fetch_vendor.sh [--force]
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENDOR_DIR="$SCRIPT_DIR/vendor"
STAMP_VALUE="reveal.js@5.1.0|katex@0.16.11-dist|cormorant-garamond@5.3.1"

if [[ "${1:-}" != "--force" && -f "$VENDOR_DIR/.stamp" ]] && [[ "$(cat "$VENDOR_DIR/.stamp")" == "$STAMP_VALUE" ]]; then
    echo "==> 离线依赖已是最新 ($STAMP_VALUE)"
    exit 0
fi

TMP_DIR="$(mktemp -d /tmp/meryu-slides-vendor.XXXXXX)"
trap 'rm -rf "$TMP_DIR"' EXIT

fetch_tarball() {
    local name="$1"
    local url="$2"
    local expected_sha1="$3"
    local archive="$TMP_DIR/$name.tgz"
    local dest="$TMP_DIR/$name"

    echo "==> 下载 $name ..."
    curl -fsSL "$url" -o "$archive"
    echo "$expected_sha1  $archive" | sha1sum -c - >/dev/null
    mkdir -p "$dest"
    tar -xzf "$archive" -C "$dest" --strip-components=1
}

fetch_tarball "reveal" \
    "https://registry.npmjs.org/reveal.js/-/reveal.js-5.1.0.tgz" \
    "dfaa4631127e739aa8ebbaa425d653e72d799e66"

fetch_tarball "katex" \
    "https://registry.npmjs.org/katex/-/katex-0.16.11.tgz" \
    "4bc84d5584f996abece5f01c6ad11304276a33f5"

fetch_tarball "cormorant" \
    "https://registry.npmjs.org/@fontsource-variable/cormorant-garamond/-/cormorant-garamond-5.3.1.tgz" \
    "50108807c0dc44f3c174307e5a2ff5230291aa12"

rm -rf "$VENDOR_DIR"
mkdir -p "$VENDOR_DIR/reveal" "$VENDOR_DIR/katex" "$VENDOR_DIR/fonts"

cp -R "$TMP_DIR/reveal/dist" "$TMP_DIR/reveal/plugin" "$VENDOR_DIR/reveal/"
[[ -f "$TMP_DIR/reveal/LICENSE" ]] && cp "$TMP_DIR/reveal/LICENSE" "$VENDOR_DIR/reveal/"

cp -R "$TMP_DIR/katex/dist" "$VENDOR_DIR/katex/"
[[ -f "$TMP_DIR/katex/LICENSE" ]] && cp "$TMP_DIR/katex/LICENSE" "$VENDOR_DIR/katex/"

cp -R "$TMP_DIR/cormorant/files" "$VENDOR_DIR/fonts/"
cp "$TMP_DIR/cormorant/index.css" "$TMP_DIR/cormorant/wght-italic.css" "$VENDOR_DIR/fonts/" 2>/dev/null || true
for css_file in "$TMP_DIR/cormorant/"*.css; do
    [[ -f "$css_file" ]] && cp "$css_file" "$VENDOR_DIR/fonts/"
done
[[ -f "$TMP_DIR/cormorant/LICENSE" ]] && cp "$TMP_DIR/cormorant/LICENSE" "$VENDOR_DIR/fonts/"

printf '%s\n' "$STAMP_VALUE" > "$VENDOR_DIR/.stamp"
echo "==> 离线依赖已就绪: $VENDOR_DIR"
