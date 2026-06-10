#!/bin/bash
# OCaml 闯关评测 — 自动安装脚本
# 用法: bash setup.sh

set -e

echo "=============================="
echo " OCaml 闯关评测 — 自动安装"
echo "=============================="

# 1. 检查 OCaml
if ! command -v ocaml &> /dev/null; then
    echo "[1/3] 安装 OCaml..."
    if command -v apt &> /dev/null; then
        sudo apt update && sudo apt install -y ocaml
    elif command -v opam &> /dev/null; then
        opam switch create 4.14.1
        eval $(opam env)
    else
        echo "请手动安装 OCaml: https://ocaml.org/docs/install.html"
        exit 1
    fi
else
    echo "[1/3] OCaml 已安装: $(ocaml --version)"
fi

# 2. 检查 Python
if ! command -v python3 &> /dev/null; then
    echo "[2/3] 安装 Python 3..."
    sudo apt install -y python3
else
    echo "[2/3] Python 3 已安装"
fi

# 3. 设置 game1 命令
echo "[3/3] 添加 game1 全局命令..."
GAME_DIR="$(cd "$(dirname "$0")" && pwd)"

# 如果已经配过就不重复加
if grep -q "alias game1=" ~/.bashrc 2>/dev/null; then
    echo "  → game1 别名已存在"
else
    echo "alias game1='$GAME_DIR/game1'" >> ~/.bashrc
    echo "  → 已添加到 ~/.bashrc（重启终端生效）"
fi

# 让当前 session 也能用
alias game1="$GAME_DIR/game1" 2>/dev/null || true

echo ""
echo "=============================="
echo " 安装完成！现在输入: game1"
echo " 或者: cd $GAME_DIR && ./game1"
echo "=============================="
