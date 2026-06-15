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
from questions import QUESTIONS, TYPE_QUESTIONS, PRACTICE_QUESTIONS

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

# ── 实践挑战 —— 来自 ocaml.org 经典练手题 ──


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
        if QUESTIONS[i].get('hidden'): continue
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
    print("  ╔══════════════════════════════════════╗")
    print("  ║  下次建议：选 2 → 6 （第 6 关）    ║")
    print("  ╚══════════════════════════════════════╝")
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
        if lv.isdigit() and 1 <= int(lv) <= len(QUESTIONS) and not QUESTIONS[int(lv)-1].get('hidden'):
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
