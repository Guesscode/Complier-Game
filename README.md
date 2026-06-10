# OCaml 闯关评测系统

OCaml 快速复习 + 类型推断 + 闯关答题 + 实践挑战，一套交互式学习工具。

## 一分钟上手

```bash
git clone https://github.com/Guesscode/Complier-Game.git
cd Complier-Game

# 需要 OCaml 4.14+
which ocaml || sudo apt install ocaml

# 启动！
./game1
```

或者更舒服的方式——加个全局别名：

```bash
echo "alias game1='$(pwd)/game1'" >> ~/.bashrc
source ~/.bashrc
game1
```

## 能做什么

```
    0) 🧠 类型推断模式    ← 猜代码类型，训练类型直觉
    1) 全部通关（1→8 关）  ← 从表达式到求值器
    2) 跳转到指定关卡      ← 跳关练习
    6) 🏋 实践挑战        ← ocaml.org 经典题
    4) 📊 往期成绩        ← 闯关记录自动保存
    5) 📋 往期疑问        ← 历史疑问回顾
```

## 文件结构

```
├── game1              ← 一键启动
├── 复习/
│   ├── ocaml_judge.py ← 评测脚本
│   ├── 答题卡/         ← 代码题在此作答
│   ├── 新手教程.txt    ← 从零入门
│   └── 玩法说明.txt    ← 关卡目标
```

## 依赖

- OCaml 4.14+（`which ocaml` 检查）
- Python 3.8+
- `utop` 可选（推荐交互学习）

```bash
# Ubuntu/Debian
sudo apt install ocaml utop

# 或用 opam
opam switch create 4.14.1
opam install utop
```

## 许可证

MIT
