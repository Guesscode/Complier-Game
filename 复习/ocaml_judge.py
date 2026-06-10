#!/usr/bin/env python3
"""
OCaml 闯关评测系统 v2
选择题支持 E 选项记录疑问，代码题通过答题卡文件作答
"""

import subprocess
import sys
import os
import tempfile
import re
import time
from datetime import datetime

BASE = os.path.dirname(os.path.abspath(__file__))
ANSWER_DIR = os.path.join(BASE, "答题卡")
LOG_DIR = os.path.join(BASE, "疑问记录")
COUNT_FILE = os.path.join(LOG_DIR, ".count")
SCORES_FILE = os.path.join(BASE, "成绩记录.json")
os.makedirs(ANSWER_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

# 读取游玩次数
PLAY_COUNT = 0
try:
    with open(COUNT_FILE) as f:
        PLAY_COUNT = int(f.read().strip())
except:
    pass
PLAY_COUNT += 1
with open(COUNT_FILE, "w") as f:
    f.write(str(PLAY_COUNT))

# 本次疑问记录文件
TIMESTAMP = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
LOG_FILE = os.path.join(LOG_DIR, f"第{PLAY_COUNT}次_{TIMESTAMP}.txt")
with open(LOG_FILE, "w", encoding="utf-8") as f:
    f.write(f"OCaml 闯关疑问记录 — 第{PLAY_COUNT}次 — {TIMESTAMP}\n")
    f.write("=" * 50 + "\n\n")

questions_count = 0  # 用于选择题编号

def log_question(question_text, user_input):
    """记录疑问到日志文件"""
    global questions_count
    questions_count += 1
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[疑问 #{questions_count}]\n")
        f.write(f"  题目: {question_text}\n")
        f.write(f"  疑问: {user_input}\n")
        f.write("-" * 40 + "\n\n")

# ── 运行 OCaml 代码 ──

def run_ocaml(code: str) -> tuple:
    """运行 OCaml 代码，返回 (stdout, stderr, success)"""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".ml", delete=False) as f:
        f.write(code)
        tmpfile = f.name
    try:
        r = subprocess.run(["ocaml", tmpfile], capture_output=True, text=True, timeout=5)
        out_lines = [l for l in r.stdout.split("\n") 
                     if l.strip() and "OCaml version" not in l and "Enter #help" not in l]
        out = "\n".join(out_lines).strip()
        stderr = r.stderr.strip()
        if r.returncode != 0 or stderr:
            return out, stderr, False
        return out, "", True
    except subprocess.TimeoutExpired:
        return "", "超时", False
    except FileNotFoundError:
        return "", "找不到 ocaml 命令", False
    except Exception as e:
        return "", str(e), False
    finally:
        try:
            os.unlink(tmpfile)
        except:
            pass


def check_output(actual: str, expected: str) -> bool:
    """检查输出是否匹配（去空格）"""
    return actual.replace(" ", "").strip() == expected.replace(" ", "").strip()


# ── 答题卡操作 ──

def extract_code_from_card(filename: str, question_id: str) -> str:
    """从答题卡文件中提取指定题目的代码"""
    if not os.path.exists(filename):
        return None
    with open(filename, encoding="utf-8") as f:
        content = f.read()
    pattern = r'\(\* ===\s*' + re.escape(question_id) + r'\s*=== \*\)([\s\S]*?)(?=\(\* ===|\Z)'
    m = re.search(pattern, content)
    if m:
        return m.group(1).strip()
    return None


def has_unfilled(code: str) -> bool:
    """检查代码中是否还有未填空的 ___"""
    return "___" in code


# ── 题目库 ──

QUESTIONS = [
    {
        "level": 1, "title": "表达式与值",
        "desc": "OCaml 里一切皆表达式，所有表达式都有值",
        "questions": [
                        {
                "id": "1a", "type": "choice",
                "q": "17 / 3 * 3 的结果是什么？",
                "opts": ["A) 15", "B) 17", "C) 5", "D) 报错"],
                "ans": "A",
                "tip": "17/3=5（整数除法），5*3=15"
            },
                        {
                "id": "1b", "type": "choice",
                "q": 'true && false || true 的结果是？',
                "opts": ["A) true", "B) false", "C) 编译错误", "D) 不确定"],
                "ans": "A",
                "tip": "&& 优先级高于 ||：true&&false=false, false||true=true"
            },
                        {
                "id": "1c", "type": "choice",
                "q": '下列哪个不是 OCaml 的运算符？',
                "opts": ["A) ^", "B) ::", "C) ++", "D) @"],
                "ans": "C",
                "tip": "++ 不是 OCaml 运算符。拼接字符串用 ^，列表用 :: 和 @"
            },
                        {
                "id": "1d", "type": "choice",
                "q": "3 + 4 * 2 的结果是？",
                "opts": ["A) 14", "B) 11", "C) 20", "D) 24"],
                "ans": "B",
                "tip": "先乘后加：4*2=8, 3+8=11"
            },
                        {
                "id": "1e", "type": "choice",
                "q": '在 utop 里输入 not (1 > 2) 的结果是？',
                "opts": ["A) true", "B) false", "C) 编译错误", "D) 不确定"],
                "ans": "A",
                "tip": "1>2=false, not false=true"
            },
        ]
    },
    {
        "level": 2, "title": "变量绑定与函数",
        "desc": "let 绑定值和函数",
        "card_file": "level2.ml",
        "questions": [
                        {
                "id": "2a", "type": "choice",
                "q": "let x = 5 in x + 3 的结果是？",
                "opts": ["A) 5", "B) 8", "C) 3", "D) 编译错误"],
                "ans": "B",
                "tip": "x 绑定为 5，x+3=8"
            },
                        {
                "id": "2b", "type": "choice",
                "q": '以下哪个是柯里化函数 let add a b = a + b 的等价形式？',
                "opts": ["A) let add = fun a b -> a + b", "B) let add = fun a -> fun b -> a + b",
                 "C) let add = a b -> a + b", "D) let add = (a,b) -> a + b"],
                "ans": "B",
                "tip": "多参数函数等价于嵌套的单参数函数"
            },
            {
                "id": "2c", "type": "fill",
                "card_id": "2c",
                "q": "定义 square x = x * x，计算 square 5",
                "expect": "25",
                "tip": "let square x = x * x"
            },
                        {
                "id": "2d", "type": "choice",
                "q": 'let _ = 42 中的 _ 是什么意思？',
                "opts": ["A) 变量名是下划线", "B) 忽略绑定的值", "C) 下划线是关键字", "D) 语法错误"],
                "ans": "B",
                "tip": "_ 表示忽略这个值，常用于不需要使用该绑定的场景"
            },
            {
                "id": "2e", "type": "fill",
                "card_id": "2e",
                "q": "写匿名函数 (fun x -> ...) 立即调用 5",
                "expect": "6",
                "tip": "(fun x -> x + 1) 5"
            },
        ]
    },
    {
        "level": 3, "title": "递归与条件",
        "desc": "递归用 let rec，if 是表达式",
        "card_file": "level3.ml",
        "questions": [
                        {
                "id": "3a", "type": "choice",
                "q": 'let rec f n = if n=0 then 1 else n * f (n-1) 是什么函数？',
                "opts": ["A) 斐波那契", "B) 阶乘", "C) 求和", "D) 幂运算"],
                "ans": "B",
                "tip": "n! = n * (n-1)!，边界 n=0 返回 1"
            },
            {
                "id": "3b", "type": "fill",
                "card_id": "3b",
                "q": "写 factorial: 递归求 n 的阶乘，求 factorial 5",
                "expect": "120",
                "tip": "if n=0 then 1 else n*f(n-1)"
            },
                        {
                "id": "3c", "type": "choice",
                "q": 'if 表达式在 OCaml 中的特点是？',
                "opts": ["A) 没有返回值", "B) 必须有 else 分支", "C) 整个 if 有返回值", "D) 只能用于布尔判断"],
                "ans": "C",
                "tip": "if 是表达式，有返回值，例如 let x = if true then 1 else 2"
            },
            {
                "id": "3d", "type": "fill",
                "card_id": "3d",
                "q": "写 max a b 返回较大的数，求 max 7 3",
                "expect": "7",
                "tip": "if a > b then a else b"
            },
            {
                "id": "3e", "type": "fill",
                "card_id": "3e",
                "q": "写递归 sum n 求 1+...+n，求 sum 10",
                "expect": "55",
                "tip": "if n=0 then 0 else n + sum (n-1)"
            },
        ]
    },
    {
        "level": 4, "title": "列表与模式匹配 ★",
        "desc": "★ 最重要的一关：match..with 是灵魂",
        "card_file": "level4.ml",
        "questions": [
                        {
                "id": "4a", "type": "choice",
                "q": 'match [1;2;3] with | [] -> 0 | h::t -> h 的结果是？',
                "opts": ["A) 0", "B) 1", "C) [1]", "D) [2;3]"],
                "ans": "B",
                "tip": "匹配 h::t，h=1，t=[2;3]，返回 h=1"
            },
                        {
                "id": "4b", "type": "choice",
                "q": '[1] @ [2] @ [3] 的结果是？',
                "opts": ["A) [1;2;3]", "B) [3;2;1]", "C) [[1];[2];[3]]", "D) 报错"],
                "ans": "A",
                "tip": "@ 是列表拼接，[1] @ [2] = [1;2], [1;2] @ [3] = [1;2;3]"
            },
            {
                "id": "4c", "type": "fill",
                "card_id": "4c",
                "q": "写 sum_list 求所有元素之和，算 [1;2;3;4;5]",
                "expect": "15",
                "tip": "[] -> 0, hd::tl -> hd + sum_list tl"
            },
            {
                "id": "4d", "type": "fill",
                "card_id": "4d",
                "q": "写 last 返回最后一个元素，求 last [10;20;30]",
                "expect": "30",
                "tip": "[x] 匹配单元素列表，_::tl 丢弃头部"
            },
            {
                "id": "4e", "type": "fill",
                "card_id": "4e",
                "q": "写 append 拼接两个列表，拼接 [1;2] 和 [3;4]",
                "expect": "1 2 3 4",
                "tip": "遍历 l1，把元素 cons 到 l2 前面"
            },
        ]
    },
    {
        "level": 5, "title": "Option 与自定义类型",
        "desc": "option 安全处理异常，type 定义新类型",
        "card_file": "level5.ml",
        "questions": [
                        {
                "id": "5a", "type": "choice",
                "q": 'Some 5 的类型是什么？',
                "opts": ["A) int", "B) int option", "C) option", "D) Some of int"],
                "ans": "B",
                "tip": "Some 5 的类型是 int option，option 是泛型类型"
            },
            {
                "id": "5b", "type": "fill",
                "card_id": "5b",
                "q": "写 head_opt: 返回列表首元素，空列表返回 None",
                "expect": "1",
                "tip": "[] -> None, hd::_ -> Some hd"
            },
            {
                "id": "5c", "type": "fill",
                "card_id": "5c",
                "q": "定义 shape 类型和 area 函数，算 Circle 2.0 面积",
                "expect": "12.56636",
                "tip": "Circle of float | Rectangle of float*float"
            },
                        {
                "id": "5d", "type": "choice",
                "q": 'type shape = Circle of float | Rectangle of float * float 是什么类型？',
                "opts": ["A) 记录类型", "B) 变体类型（ADT）", "C) 元组类型", "D) 列表类型"],
                "ans": "B",
                "tip": "用 | 分隔构造子的叫变体类型（代数数据类型）"
            },
                        {
                "id": "5e", "type": "choice",
                "q": '在 let alice = { name = "Alice"; age = 30 } 中，alice 是什么类型？',
                "opts": ["A) 变体", "B) 记录", "C) 元组", "D) 列表"],
                "ans": "B",
                "tip": "用 { 字段 = 值 } 创建的是记录类型"
            },
        ]
    },
    {
        "level": 6, "title": "高阶函数",
        "desc": "函数也是值，可以传参",
        "card_file": "level6.ml",
        "questions": [
                        {
                "id": "6a", "type": "choice",
                "q": 'List.map (fun x -> x * 3) [1;2;3] 的结果？',
                "opts": ["A) [1;2;3]", "B) [3;6;9]", "C) [3;4;5]", "D) [1;4;9]"],
                "ans": "B",
                "tip": "每个元素乘 3：1→3, 2→6, 3→9"
            },
                        {
                "id": "6b", "type": "choice",
                "q": 'List.filter (fun x -> x > 2) [1;2;3;4] 的结果？',
                "opts": ["A) [1;2]", "B) [3;4]", "C) [1;2;3;4]", "D) []"],
                "ans": "B",
                "tip": "保留大于 2 的元素：3 和 4"
            },
            {
                "id": "6c", "type": "oj",
                "card_id": "6c",
                "q": "用 List.filter 选出 [1;2;3;4;5;6] 中的偶数",
                "expect": "2 4 6",
                "tip": "List.filter (fun x -> x mod 2 = 0)"
            },
            {
                "id": "6d", "type": "oj",
                "card_id": "6d",
                "q": "用 fold_left 反转 [1;2;3]",
                "expect": "3 2 1",
                "tip": "fold_left (fun acc x -> x :: acc) []"
            },
        ]
    },
    {
        "level": 7, "title": "模块系统",
        "desc": "module/sig/struct",
        "card_file": "level7.ml",
        "questions": [
                        {
                "id": "7a", "type": "choice",
                "q": 'OCaml 模块中 sig 和 struct 的关系是？',
                "opts": ["A) sig 定义接口，struct 是实现", "B) sig 是实现，struct 是接口",
                 "C) 两者含义相同", "D) sig 是类型，struct 是值"],
                "ans": "A",
                "tip": "sig = signature（签名，接口），struct = structure（实现）"
            },
            {
                "id": "7b", "type": "oj",
                "card_id": "7b",
                "q": "定义 IntSet 模块（empty, add, mem），测试 add 3 empty",
                "expect": "3",
                "tip": "module IntSet = struct ... end"
            },
                        {
                "id": "7c", "type": "choice",
                "q": "module type STACK = sig type 'a t end 中 'a t 为什么是抽象的？",
                "opts": ["A) 因为签名里没写具体类型", "B) 因为 t 是关键字",
                 "C) 为了隐藏实现细节", "D) A 和 C 都对"],
                "ans": "D",
                "tip": "签名中的 type 默认是抽象的，外部不知道具体实现"
            },
        ]
    },
    {
        "level": 8, "title": "综合项目：表达式求值器",
        "desc": "用全部知识写一个解释器",
        "card_file": "level8.ml",
        "questions": [
            {
                "id": "8a", "type": "oj",
                "card_id": "8a",
                "q": "定义 expr 类型和 eval 函数，计算 (3+4*5)",
                "expect": "23",
                "tip": "type expr = Int of int | Add of ... | Mul of ..."
            },
            {
                "id": "8b", "type": "oj",
                "card_id": "8b",
                "q": "给求值器加除法，除零返回 error",
                "expect": "error",
                "tip": "Div 分支：除零返回 None"
            },
            {
                "id": "8c", "type": "oj",
                "card_id": "8c",
                "q": "写 string_of_expr 打印 (3+(4*5))",
                "expect": "(3 + (4 * 5))",
                "tip": "递归遍历 AST 加括号"
            },
        ]
    },
]

# ── 交互函数 ──

def ask_choice(q) -> bool:
    """选择题，支持 E 选项记录疑问"""
    print(f"\n  {q['q']}")
    for opt in q['opts']:
        print(f"    {opt}")
    print(f"    E) 我有疑问（记录到文件）")
    
    ans = input("  你的答案: ").strip().upper()
    
    if ans == "E":
        print("  📝 请描述你的疑问（输入完按回车）：")
        doubt = input("  > ").strip()
        log_question(q['q'], doubt)
        print(f"  ✅ 已记录！疑问保存在：{LOG_FILE}")
        print(f"  💡 小提示：{q['tip']}")
        return False
    
    if ans == q['ans'].upper():
        print("  ✅ 正确！")
        return True
    else:
        print(f"  ❌ 错误。正确答案是 {q['ans']}")
        print(f"  💡 {q['tip']}")
        return False


def show_template(card_file: str, card_id: str):
    """从答题卡中提取代码模板并显示"""
    code = extract_code_from_card(card_file, card_id)
    if code is None:
        return
    print(f"  ┌─ 代码模板 ──────────────────────────────")
    for line in code.split("\n"):
        marker = "  ⨯ " if "___" in line else "    "
        print(f"{marker}{line}")
    print(f"  └──────────────────────────────────────────")


def ask_fill(level_idx, q) -> bool:
    """填空题：去答题卡写代码"""
    level = QUESTIONS[level_idx]
    card_file = os.path.join(ANSWER_DIR, level['card_file'])
    card_id = q['card_id']
    
    print(f"\n  {q['q']}")
    
    # 显示代码模板，标出填空位置
    show_template(card_file, card_id)
    
    print(f"\n  📁 答题卡文件：{card_file}")
    print(f"     找 `(* === {card_id} === *)` 标记")
    print(f"     把 ___ 替换成正确的代码，保存后回车继续")
    input("  [按回车确认已填完] > ")
    
    code = extract_code_from_card(card_file, card_id)
    if code is None:
        print(f"  ❌ 在答题卡中没找到题目标记 `(* === {card_id} === *)`")
        print(f"  💡 {q['tip']}")
        return False
    
    if has_unfilled(code):
        print(f"  ❌ 还有 ___ 未填空！请全部替换后再试")
        return False
    
    out, err, ok = run_ocaml(code)
    if not ok:
        print(f"  ❌ 代码运行出错：{err}")
        print(f"  💡 {q['tip']}")
        return False
    
    if check_output(out, q['expect']):
        print(f"  ✅ 正确！输出：{out}")
        return True
    else:
        print(f"  ❌ 输出不匹配。预期：{q['expect']}，实际：{out}")
        print(f"  💡 {q['tip']}")
        return False


def ask_oj(level_idx, q) -> bool:
    """OJ 题：去答题卡写完整代码"""
    level = QUESTIONS[level_idx]
    card_file = os.path.join(ANSWER_DIR, level['card_file'])
    card_id = q['card_id']
    
    print(f"\n  {q['q']}")
    print(f"  📁 请在答题卡中完成：{card_file}")
    print(f"     找 `(* === {card_id} === *)` 标记，自己写完整代码")
    print(f"     保存后按回车继续")
    input("  [按回车确认已写完] > ")
    
    code = extract_code_from_card(card_file, card_id)
    if code is None:
        print(f"  ❌ 在答题卡中没找到题目标记 `(* === {card_id} === *)`")
        print(f"  💡 {q['tip']}")
        return False
    
    out, err, ok = run_ocaml(code)
    if not ok:
        print(f"  ❌ 代码运行出错：{err}")
        print(f"  💡 {q['tip']}")
        return False
    
    if check_output(out, q['expect']):
        print(f"  ✅ 正确！输出：{out}")
        return True
    else:
        print(f"  ❌ 输出不匹配。预期：{q['expect']}，实际：{out}")
        print(f"  💡 {q['tip']}")
        return False



# ── 类型推断模式 ──

TYPE_QUESTIONS = [
    {
        "level": "T1", "title": "基础类型",
        "desc": "认识 OCaml 中基本的类型标注",
        "questions": [
            {"id": "t1a", "type": "choice", "q": "42 的类型是什么？",
             "opts": ["A) float", "B) int", "C) 'a", "D) int->int"], "ans": "B",
             "tip": "整数字面量的类型是 int"},
            {"id": "t1b", "type": "choice", "q": "3.14 的类型是什么？",
             "opts": ["A) int", "B) float", "C) 'a", "D) float->float"], "ans": "B",
             "tip": "浮点数字面量的类型是 float"},
            {"id": "t1c", "type": "choice", "q": "true 的类型是什么？",
             "opts": ["A) int", "B) string", "C) bool", "D) 'a"], "ans": "C",
             "tip": "布尔值 true/false 的类型是 bool"},
            {"id": "t1d", "type": "choice", "q": "[1;2;3] 的类型是什么？",
             "opts": ["A) int", "B) int list", "C) 'a list", "D) list"], "ans": "B",
             "tip": "整数列表的类型是 int list"},
            {"id": "t1e", "type": "choice", "q": 'print_endline "hello" 返回值的类型是什么？',
             "opts": ["A) string", "B) int", "C) unit", "D) 'a"], "ans": "C",
             "tip": "print_endline 返回 ()，类型是 unit"},
            {"id": "t1f", "type": "choice", "q": "[] 的类型是什么？",
             "opts": ["A) 报错", "B) int list", "C) 'a list", "D) list"], "ans": "C",
             "tip": "空列表是多态的，类型为 'a list"},
        ]
    },
    {
        "level": "T2", "title": "函数类型与 'a",
        "desc": "函数签名和泛型 'a",
        "questions": [
            {"id": "t2a", "type": "choice", "q": "let add x y = x + y 的类型是？",
             "opts": ["A) 'a -> 'a -> 'a", "B) int -> int -> int", "C) int -> int", "D) 'a -> 'b -> 'c"],
             "ans": "B", "tip": "+ 要求 int，参数和返回值都是 int"},
            {"id": "t2b", "type": "choice", "q": "let id x = x 的类型是？",
             "opts": ["A) int -> int", "B) 'a -> 'a", "C) 'a -> 'b", "D) 'a"],
             "ans": "B", "tip": "id 返回传入的参数，类型不变：'a -> 'a"},
            {"id": "t2c", "type": "choice", "q": "let first x y = x 的类型是？",
             "opts": ["A) 'a -> 'b -> 'a", "B) 'a -> 'a -> 'a", "C) 'a -> 'b -> 'b", "D) int -> int -> int"],
             "ans": "A", "tip": "返回第一个参数，类型 'a"},
            {"id": "t2d", "type": "choice", "q": "let second x y = y 的类型是？",
             "opts": ["A) 'a -> 'b -> 'a", "B) 'a -> 'b -> 'b", "C) 'a -> 'a -> 'a", "D) 'a -> 'b -> 'c"],
             "ans": "B", "tip": "返回第二个参数，类型 'b"},
            {"id": "t2e", "type": "choice", "q": "fun x -> x + 1 的类型是？",
             "opts": ["A) 'a -> 'a", "B) int -> int", "C) 'a -> int", "D) float -> float"],
             "ans": "B", "tip": "+ 1 要求 x 是 int"},
            {"id": "t2f", "type": "choice", "q": "List.length 的类型是？",
             "opts": ["A) 'a list -> 'a", "B) 'a list -> int", "C) 'a list -> 'a list", "D) int -> int"],
             "ans": "B", "tip": "length 返回 int，不管列表里装什么"},
            {"id": "t2g", "type": "choice", "q": "let f x y z = x 的类型是？",
             "opts": ["A) 'a -> 'b -> 'c -> 'a", "B) 'a -> 'a -> 'a -> 'a",
                      "C) 'a -> 'b -> 'c -> 'b", "D) int -> int -> int -> int"],
             "ans": "A", "tip": "三个参数，返回第一个"},
        ]
    },
    {
        "level": "T3", "title": "高阶函数类型",
        "desc": "List 模块高阶函数签名",
        "questions": [
            {"id": "t3a", "type": "choice", "q": "List.hd 的类型是？",
             "opts": ["A) 'a list -> 'a list", "B) 'a list -> 'a", "C) 'a -> 'a list", "D) 'a list -> int"],
             "ans": "B", "tip": "取列表第一个元素：'a list -> 'a"},
            {"id": "t3b", "type": "choice", "q": "List.map 的类型是？",
             "opts": ["A) ('a -> 'b) -> 'a list -> 'b list", "B) ('a -> 'a) -> 'a list -> 'a list",
                      "C) 'a list -> ('a -> 'b) -> 'b list", "D) ('a -> 'b) -> 'a list -> 'a list"],
             "ans": "A", "tip": "map f [a;b] = [f a; f b]，类型变了"},
            {"id": "t3c", "type": "choice", "q": "List.filter 的类型是？",
             "opts": ["A) ('a -> bool) -> 'a list -> 'b list", "B) ('a -> bool) -> 'a list -> 'a list",
                      "C) ('a -> 'a) -> 'a list -> 'a list", "D) bool -> 'a list -> 'a list"],
             "ans": "B", "tip": "filter 筛选元素，不改变元素类型"},
            {"id": "t3d", "type": "choice", "q": "List.iter 的类型是？",
             "opts": ["A) ('a -> unit) -> 'a list -> unit", "B) ('a -> 'a) -> 'a list -> 'a list",
                      "C) ('a -> unit) -> 'a list -> 'a list", "D) ('a -> 'b) -> 'a list -> unit"],
             "ans": "A", "tip": "iter 执行副作用，返回 unit"},
            {"id": "t3e", "type": "choice", "q": "List.fold_left 的类型是？",
             "opts": ["A) ('a -> 'b -> 'a) -> 'a -> 'b list -> 'a",
                      "B) ('a -> 'b -> 'b) -> 'a -> 'b list -> 'b",
                      "C) ('a -> 'b -> 'a) -> 'b list -> 'a -> 'a",
                      "D) ('a -> 'a) -> 'a -> 'a list -> 'a"],
             "ans": "A", "tip": "fold_left f init [x] = f init x，累计值 'a，元素 'b"},
            {"id": "t3f", "type": "choice", "q": "List.fold_right 的类型是？",
             "opts": ["A) ('a -> 'b -> 'b) -> 'a list -> 'b -> 'b",
                      "B) ('a -> 'b -> 'a) -> 'a list -> 'b -> 'a",
                      "C) ('a -> 'b -> 'b) -> 'b -> 'a list -> 'b",
                      "D) ('a -> 'a -> 'a) -> 'a list -> 'a -> 'a"],
             "ans": "A", "tip": "fold_right f [x] init = f x init，元素 'a，累计 'b"},
            {"id": "t3g", "type": "choice", "q": "List.rev 的类型是？",
             "opts": ["A) 'a list -> 'a list", "B) 'a list -> 'a", "C) 'a -> 'a list", "D) 'a list -> int"],
             "ans": "A", "tip": "反转列表，类型不变：'a list -> 'a list"},
            {"id": "t3h", "type": "choice", "q": "List.mem 的类型是？",
             "opts": ["A) 'a -> 'a list -> bool", "B) 'a -> 'a list -> 'a",
                      "C) 'a -> 'a list -> 'a option", "D) 'a -> 'a list -> int"],
             "ans": "A", "tip": "mem 检查是否在列表中：'a -> 'a list -> bool"},
        ]
    },
    {
        "level": "T4", "title": "Option 与特殊类型",
        "desc": "option、tuple、nested list",
        "questions": [
            {"id": "t4a", "type": "choice", "q": "Some 42 的类型是？",
             "opts": ["A) int", "B) int option", "C) 'a option", "D) option"],
             "ans": "B", "tip": "Some 42 包含一个 int，类型是 int option"},
            {"id": "t4b", "type": "choice", "q": "None 的类型是？",
             "opts": ["A) 报错", "B) 'a option", "C) None 类型", "D) int option"],
             "ans": "B", "tip": "None 是多态的，类型为 'a option"},
            {"id": "t4c", "type": "choice", "q": "let safe_div x y = if y=0 then None else Some (x/y) 的类型是？",
             "opts": ["A) int -> int -> bool", "B) int -> int -> int option",
                      "C) 'a -> 'a -> 'a option", "D) int -> int -> int"],
             "ans": "B", "tip": "x/y 是整数除法，返回 int option"},
            {"id": "t4d", "type": "choice", "q": "[[1];[2;3];[]] 的类型是？",
             "opts": ["A) int list", "B) int list list", "C) 'a list list", "D) int list list list"],
             "ans": "B", "tip": "列表的列表，内部装 int"},
            {"id": "t4e", "type": "choice", "q": '(1, "hello", true) 的类型是？',
             "opts": ["A) int * string * bool", "B) (int, string, bool)", "C) int -> string -> bool", "D) 3-tuple"],
             "ans": "A", "tip": "OCaml 元组用 * 分隔类型"},
            {"id": "t4f", "type": "choice", "q": "let f (x, y) = x + y 的类型是？",
             "opts": ["A) int -> int -> int", "B) (int * int) -> int", "C) 'a -> 'b -> 'c", "D) int * int -> int"],
             "ans": "B", "tip": "f 接收元组 (x,y)，x 和 y 都是 int"},
        ]
    },
    {
        "level": "T5", "title": "综合挑战",
        "desc": "混合题型",
        "questions": [
            {"id": "t5a", "type": "choice", "q": "let compose f g x = f (g x) 的类型是？",
             "opts": ["A) ('a -> 'b) -> ('c -> 'a) -> 'c -> 'b", "B) ('a -> 'b) -> ('a -> 'c) -> 'a -> 'b",
                      "C) ('a -> 'b) -> ('b -> 'c) -> 'a -> 'c", "D) ('a -> 'b) -> ('c -> 'd) -> 'a -> 'b"],
             "ans": "A", "tip": "g x 返回 'a，f 接收 'a 返回 'b，x 的类型 'c"},
            {"id": "t5b", "type": "choice", "q": "let apply f x = f x 的类型是？",
             "opts": ["A) ('a -> 'b) -> 'a -> 'b", "B) 'a -> 'b -> 'a", "C) ('a -> 'b) -> 'b -> 'a", "D) ('a -> 'b) -> 'a -> 'a"],
             "ans": "A", "tip": "apply 接收函数 f 和参数 x，把 x 传给 f"},
            {"id": "t5c", "type": "choice", "q": "let rec last = function [] -> None | [x] -> Some x | _::tl -> last tl 的类型是？",
             "opts": ["A) 'a list -> 'a option", "B) 'a list -> 'a", "C) 'a list -> bool", "D) int list -> int option"],
             "ans": "A", "tip": "你写的 last 函数！接收任意列表，返回 option"},
            {"id": "t5d", "type": "choice", "q": "let rec map f = function [] -> [] | h::t -> f h :: map f t 的类型是？",
             "opts": ["A) ('a -> 'b) -> 'a list -> 'b list", "B) ('a -> 'a) -> 'a list -> 'a list",
                      "C) ('a -> 'b) -> 'a list -> 'a list", "D) ('a -> 'b) -> 'b list -> 'a list"],
             "ans": "A", "tip": "手写 map：f h 把 'a 变 'b"},
        ]
    },
]

# ── 实践挑战 —— 来自 ocaml.org 经典练手题 ──

PRACTICE_QUESTIONS = [
    {
        "level": "P1", "title": "列表长度",
        "desc": "实现 length 函数，返回列表元素个数",
        "card_file": "practice.ml",
        "questions": [
            {
                "id": "p1a", "type": "fill",
                "card_id": "p1a",
                "q": "实现 length 函数，返回列表长度",
                "expect": "4",
                "tip": "[] -> 0, _::tl -> 1 + length tl"
            },
            {
                "id": "p1b", "type": "fill",
                "card_id": "p1b",
                "q": "实现 reverse 函数，反转列表",
                "expect": "3 2 1",
                "tip": "用 fold_left (fun acc x -> x :: acc) [] 或者递归"
            },
        ]
    },
    {
        "level": "P2", "title": "列表算法",
        "desc": "经典列表操作",
        "card_file": "practice.ml",
        "questions": [
            {
                "id": "p2a", "type": "fill",
                "card_id": "p2a",
                "q": "实现 is_palindrome，判断列表是否回文（正反相同）",
                "expect": "true",
                "tip": "palindrome [1;2;1] = true, palindrome [1;2] = false"
            },
            {
                "id": "p2b", "type": "fill",
                "card_id": "p2b",
                "q": "实现 duplicate，把每个元素复制两份",
                "expect": "1 1 2 2 3 3",
                "tip": "duplicate [1;2;3] = [1;1;2;2;3;3]"
            },
            {
                "id": "p2c", "type": "fill",
                "card_id": "p2c",
                "q": "实现 compress，去掉列表中相邻的重复元素",
                "expect": "1 2 3",
                "tip": "compress [1;1;2;3;3;3] = [1;2;3]"
            },
        ]
    },
    {
        "level": "P3", "title": "数学算法",
        "desc": "数论和算术",
        "card_file": "practice.ml",
        "questions": [
            {
                "id": "p3a", "type": "fill",
                "card_id": "p3a",
                "q": "实现 gcd，求最大公约数（欧几里得算法）",
                "expect": "4",
                "tip": "gcd a b = if b=0 then a else gcd b (a mod b)"
            },
            {
                "id": "p3b", "type": "fill",
                "card_id": "p3b",
                "q": "实现 is_prime，判断一个数是否为质数",
                "expect": "true",
                "tip": "质数大于1且只能被1和自身整除"
            },
        ]
    },
]


# ── 主流程 ──

def run_level(idx, collect=None):
    """运行指定关卡"""
    level = QUESTIONS[idx]
    print()
    banner = f"  第 {level['level']} 关：{level['title']}"
    print("=" * 50)
    print(banner)
    print(f"  {level['desc']}")
    if 'card_file' in level:
        print(f"  答题卡：{ANSWER_DIR}/{level['card_file']}")
    print("=" * 50)
    
    correct = 0
    total = len(level['questions'])
    
    for q in level['questions']:
        if q['type'] == 'choice':
            ok = ask_choice(q)
        elif q['type'] == 'fill':
            ok = ask_fill(idx, q)
        elif q['type'] == 'oj':
            ok = ask_oj(idx, q)
        else:
            ok = False
        if ok:
            correct += 1
    
    pct = correct / total * 100
    stars = "⭐" * (correct // max(1, total // 5))
    print(f"\n  📊 本关得分：{correct}/{total} ({pct:.1f}%)  {stars}")
    
    if pct < 60:
        print(f"  📖 低于 60%，建议复习新手教程后再来")
    
    # 保存单关成绩
    if collect is None:
        name = f"第{level['level']}关 {level['title']}"
        save_score(PLAY_COUNT, [(correct, total, name)], correct, total)
    
    if collect is not None:
        collect.append((correct, total, f"第{level['level']}关 {level['title']}"))
    
    return correct, total


def run_all():
    """全部通关"""
    total_correct = 0
    total_questions = 0
    level_scores = []
    for i in range(len(QUESTIONS)):
        c, t = run_level(i, collect=level_scores)
        total_correct += c
        total_questions += t
    
    # 保存总成绩
    save_score(PLAY_COUNT, level_scores, total_correct, total_questions)
    
    pct = total_correct / total_questions * 100 if total_questions else 0
    print()
    print("=" * 50)
    print(f"  🏆 总成绩：{total_correct}/{total_questions} ({pct:.1f}%)")
    if pct == 100:
        print("  🌟 满分通关！")
    elif pct >= 80:
        print("  ✨ 优秀！")
    elif pct >= 60:
        print("  ✅ 及格")
    else:
        print("  📖 仍需努力")
    print("=" * 50)
    
    # 提醒看疑问记录
    show_log_reminder()


def show_log_reminder():
    """提醒查看疑问记录"""
    with open(LOG_FILE, encoding="utf-8") as f:
        content = f.read()
    if "[疑问" in content:
        print()
        print("=" * 50)
        print("  📋 你在本次闯关中记录了以下疑问：")
        print(f"     文件：{LOG_FILE}")
        with open(LOG_FILE, encoding="utf-8") as f:
            for line in f:
                if line.startswith("[疑问"):
                    print(f"     {line.strip()}")
        print()
        print("  💡 建议：")
        print("     1. 带着这个文件去问 AI 或同学")
        print("     2. 每解决一个疑问，在文件里标记 ✅")
        print("=" * 50)


# ── 成绩与疑问记录 ──

def save_score(play_count: int, level_scores: list, total_correct: int, total_qs: int):
    """保存一次闯关成绩"""
    import json
    record = {
        "play": play_count,
        "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "total": f"{total_correct}/{total_qs}",
        "pct": round(total_correct / total_qs * 100, 1) if total_qs else 0,
        "levels": []
    }
    for ls in level_scores:
        c, t, name = ls
        record["levels"].append({
            "name": name,
            "score": f"{c}/{t}",
            "pct": round(c / t * 100, 1) if t else 0
        })
    try:
        scores = json.load(open(SCORES_FILE))
    except:
        scores = []
    scores.append(record)
    json.dump(scores, open(SCORES_FILE, "w", encoding="utf-8"), ensure_ascii=False, indent=2)


def show_scores():
    """显示往期成绩（简洁版）"""
    import json
    try:
        scores = json.load(open(SCORES_FILE))
    except:
        print("\n  📭 还没有成绩记录，快去闯关吧！")
        return
    print("\n  📊 往期成绩")
    print("  " + "─" * 36)
    print(f"  {'#':>3}  {'时间':>14}  {'得分':>10}")
    print("  " + "─" * 36)
    for s in reversed(scores[-15:]):
        print(f"  {s['play']:>3}  {s['time']:>14}  {s['total']:>8}  {s['pct']}%")
    print("  " + "─" * 36)
    if len(scores) > 15:
        print(f"  ... 共 {len(scores)} 次记录")


def show_previous_questions():
    """查看往期疑问记录"""
    files = sorted([f for f in os.listdir(LOG_DIR) if f.endswith(".txt") and not f.startswith(".")])
    if not files:
        print("\n  📭 还没有疑问记录")
        return
    print(f"\n  📋 往期疑问记录（共 {len(files)} 份）")
    print("  " + "─" * 46)
    for i, f in enumerate(files, 1):
        # 提取简短预览
        path = os.path.join(LOG_DIR, f)
        with open(path, encoding="utf-8") as fh:
            first = fh.readline().strip()[:50]
        print(f"  {i:>2}. {f[:25]:<25} {first}")
    print("  " + "─" * 46)
    sel = input("  输入编号查看详情（回车返回）: ").strip()
    if sel.isdigit() and 1 <= int(sel) <= len(files):
        path = os.path.join(LOG_DIR, files[int(sel) - 1])
        with open(path, encoding="utf-8") as fh:
            content = fh.read()
        print(f"\n  {'='*50}")
        print(content)
        print(f"  {'='*50}")
        input("  按回车返回")


def ask_for_questions():
    """闯关结束后主动询问用户疑问"""
    print()
    print("=" * 50)
    print("  💬 关于这次闯关，还有什么疑问吗？")
    print("  （输入问题按回车记录，直接回车跳过）")
    ans = input("  > ").strip()
    if ans:
        log_question("[主动记录] 闯关结束后的疑问", ans)
        print("  ✅ 已记录！")
    print("=" * 50)



def run_type_inference():
    """类型推断模式：猜代码的类型"""
    print()
    print("=" * 50)
    print("  🧠 类型推断模式")
    print("  看代码猜类型——OCaml 编译器的视角")
    print("=" * 50)
    print()
    print("  💡 建议：在 utop 里输入代码验证你的猜测")
    print()
    
    correct = 0
    total = 0
    
    for level in TYPE_QUESTIONS:
        print()
        print(f"  --- {level['level']}: {level['title']} ---")
        print(f"  {level['desc']}")
        
        for q in level['questions']:
            total += 1
            print(f"\n  [{level['level']}] 题 {q['id']}")
            ok = ask_choice(q)
            if ok:
                correct += 1
    
    pct = correct / total * 100 if total else 0
    print(f"\n  📊 类型推断得分：{correct}/{total} ({pct:.1f}%)")
    if total > 0:
        save_score(PLAY_COUNT, [(correct, total, "类型推断")], correct, total)


def run_practice():
    """实践挑战：来自 ocaml.org 的经典练手题"""
    print()
    print("=" * 50)
    print("  🏋️  实践挑战")
    print("  来自 ocaml.org 的经典练手题")
    print("=" * 50)
    
    correct = 0
    total = 0
    
    for q in PRACTICE_QUESTIONS:
        print()
        print(f"  --- {q['level']}: {q['title']} ---")
        print(f"  {q['desc']}")
        
        for q_item in q['questions']:
            total += 1
            card_file = os.path.join(ANSWER_DIR, q['card_file'])
            print(f"\n   题 {q_item['id']}")
            show_template(card_file, q_item['card_id'])
            print(f"\n  📁 答题卡：{card_file}")
            print(f"    找 `(* === {q_item['card_id']} === *)`")
            input("    [按回车确认已写完] > ")
            
            code = extract_code_from_card(card_file, q_item['card_id'])
            if code is None or has_unfilled(code):
                print(f"    ❌ 未完成，请先填空")
                continue
            
            out, err, ok = run_ocaml(code)
            if ok and check_output(out, q_item['expect']):
                print(f"    ✅ 正确！输出：{out}")
                correct += 1
            else:
                print(f"    ❌ 错误。预期：{q_item['expect']}，实际：{out}")
                print(f"    💡 {q_item['tip']}")
    
    pct = correct / total * 100 if total else 0
    print(f"\n  📊 挑战得分：{correct}/{total} ({pct:.1f}%)")
    save_score(PLAY_COUNT, [(correct, total, "实践挑战")], correct, total)


def show_answers(idx):
    """查看标准答案"""
    level = QUESTIONS[idx]
    print()
    print(f"  第 {level['level']} 关：{level['title']} — 参考答案")
    print("=" * 50)
    
    for q in level['questions']:
        print(f"\n  --- 题 {q['id']} ---")
        print(f"  题目: {q['q']}")
        if q['type'] == 'choice':
            print(f"  答案: {q['ans']}")
        else:
            print(f"  预期输出: {q['expect']}")
        print(f"  💡 {q['tip']}")


def main():
    print()
    print(f"🎮 OCaml 闯关评测 — 第 {PLAY_COUNT} 次")
    print("=" * 50)
    print()
    print("  请选择模式：")
    print("    0) 🧠 类型推断模式")
    print("    1) 全部通关（1→8 关）")
    print("    2) 跳转到指定关卡")
    print("    3) 查看某关标准答案")
    print("    4) 📊 往期成绩")
    print("    5) 📋 往期疑问")
    print("    6) \U0001F3CB 实践挑战（ocaml.org 经典题）")
    print("    7) 退出")
    print()
    
    mode = input("  请输入数字: ").strip()
    
    if mode == "7":
        show_log_reminder()
        return
    elif mode == "0":
        run_type_inference()
    elif mode == "2":
        lv = input("  关卡号 (1-8): ").strip()
        if lv.isdigit() and 1 <= int(lv) <= len(QUESTIONS):
            run_level(int(lv) - 1)
        else:
            print("  无效关卡号")
    elif mode == "3":
        lv = input("  关卡号 (1-8): ").strip()
        if lv.isdigit() and 1 <= int(lv) <= len(QUESTIONS):
            show_answers(int(lv) - 1)
        else:
            print("  无效关卡号")
    elif mode == "4":
        show_scores()
    elif mode == "5":
        show_previous_questions()
    elif mode == "6":
        run_practice()
    else:
        run_all()
    
    show_log_reminder()
    if mode in ("0", "2", "6") or mode not in ("3", "4", "5", "7"):
        ask_for_questions()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n  再见！")
        show_log_reminder()
        sys.exit(0)
