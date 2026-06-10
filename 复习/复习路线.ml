(**
 * OCaml 快速复习 —— 8 级平滑学习路径
 *
 * 在 utop 中加载： #use "复习/复习路线.ml";;
 * 在终端运行：    cat 复习/复习路线.ml | ocaml
 * 或用 utop：    utop -stdin < 复习/复习路线.ml
 *)

(* ==================== Level 1: 一切皆表达式 ==================== *)

print_endline "========================================";;
print_endline "  Level 1: 表达式与值（一切皆表达式）";;
print_endline "========================================";;
print_newline ();;

(* 基本字面量 *)
42;;
3.14;;
true;;
'a';;
"hello ocaml";;

(* 算术运算 *)
1 + 2;;
17 / 3;;             (* 整数除法，结果是 5 *)
17 mod 3;;           (* 取余，结果是 2 *)
17.0 /. 3.0;;        (* 浮点除法用 /. 不是 / *)
2.0 ** 3.0;;         (* 乘方 *)
"Hello" ^ " " ^ "World";;  (* 字符串拼接用 ^ *)

(* 比较运算符 *)
1 = 1;;              (* 等于（不是赋值！） *)
1 <> 2;;             (* 不等于 *)

(* 逻辑运算 *)
true && false;;
true || false;;
not true;;

print_endline "";;
print_endline "--- 练习：试试这些 ---";;
(* 1 + 2 * 3;; *)
(* "ocaml" ^ " is " ^ "fun";; *)
(* 1 = 1 && 2 < 3;; *)

(* ==================== Level 2: 变量绑定与函数 ==================== *)

print_endline "";;
print_endline "========================================";;
print_endline "  Level 2: 变量绑定与函数";;
print_endline "========================================";;
print_newline ();;

(* let x = e —— 不是赋值，是把 e 的值"绑定"到名字 x *)
let x = 42;;
let name = "ocaml";;

(* 函数定义 *)
let add a b = a + b;;
add 3 4;;

(* 函数调用不需要括号！ *)
(* add 3 4       ✅ *)
(* add(3,4)      ❌ Python 风格，在 OCaml 里含义不同 *)

(* 匿名函数 (lambda) *)
fun x -> x + 1;;
(fun x -> x + 1) 5;;

(* 柯里化：多参数函数 = 嵌套的单参数函数 *)
let add' = fun a -> fun b -> a + b;;
add' 3 4;;

(* 局部绑定：let ... in *)
let z =
  let a = 10 in
  let b = 20 in
  a + b
;;

(* ==================== Level 3: 递归与条件 ==================== *)

print_endline "";;
print_endline "========================================";;
print_endline "  Level 3: 递归与条件";;
print_endline "========================================";;
print_newline ();;

(* 递归函数必须用 let rec *)
let rec factorial n =
  if n = 0 then 1
  else n * factorial (n - 1)
;;
factorial 5;;

let rec fib n =
  if n = 0 then 0
  else if n = 1 then 1
  else fib (n - 1) + fib (n - 2)
;;
fib 10;;

(* 副作用输出 *)
print_string "hello ";;
print_endline "world";;
Printf.printf "fib(%d) = %d\n" 10 (fib 10);;

(* ==================== Level 4: 列表与模式匹配（核心！） ==================== *)

print_endline "";;
print_endline "========================================";;
print_endline "  Level 4: 列表与模式匹配 ★";;
print_endline "========================================";;
print_newline ();;

(* 列表：用 ; 分隔，不是逗号！ *)
let nums = [1; 2; 3; 4; 5];;
let strs = ["a"; "b"; "c"];;

(* :: cons 操作符——在头部添加元素 *)
1 :: [2; 3; 4];;
[1; 2; 3] = 1 :: 2 :: 3 :: [];;

(* @ 列表拼接 *)
[1; 2] @ [3; 4];;

(* --- 模式匹配：OCaml 的灵魂 --- *)
(* 基本形式：match expr with | pattern1 -> result1 | pattern2 -> result2 *)

let rec sum_list lst =
  match lst with
  | [] -> 0
  | hd :: tl -> hd + sum_list tl
;;
sum_list [1; 2; 3; 4; 5];;

(* 匹配特定长度——取最后一个元素 *)
let rec last lst =
  match lst with
  | [] -> failwith "empty list"
  | [x] -> x
  | _ :: tl -> last tl
;;
last [1; 2; 3];;

(* function 关键字——match 的简写 *)
let rec length = function
  | [] -> 0
  | _ :: tl -> 1 + length tl
;;
length [10; 20; 30];;

(* 多模式合并用 | *)
let is_empty = function
  | [] | _ :: [] -> true   (* 0 或 1 个元素 *)
  | _ -> false
;;
is_empty [];;
is_empty [1];;
is_empty [1; 2];;

(* ==================== Level 5: Option 与自定义类型 ==================== *)

print_endline "";;
print_endline "========================================";;
print_endline "  Level 5: Option 与自定义类型";;
print_endline "========================================";;
print_newline ();;

(* type 'a option = None | Some of 'a *)
(* 安全处理"可能没值"的情况 *)

let safe_div x y =
  if y = 0 then None
  else Some (x / y)
;;
safe_div 10 2;;
safe_div 10 0;;

(* 解包 option *)
match safe_div 10 2 with
| Some v -> Printf.printf "10/2 = %d\n" v
| None -> print_endline "error"
;;

(* --- 变体类型 (Variant) --- *)
type shape =
  | Circle of float
  | Rectangle of float * float
;;

let area = function
  | Circle r -> 3.14159 *. r *. r
  | Rectangle (w, h) -> w *. h
;;
area (Circle 2.0);;
area (Rectangle (3.0, 4.0));;

(* --- 记录类型 (Record) --- *)
type person = {
  name : string;
  age  : int;
};;

let alice = { name = "Alice"; age = 30 };;
alice.name;;

(* 复制并修改字段 *)
let bob = { alice with name = "Bob" };;

(* ==================== Level 6: 高阶函数 ==================== *)

print_endline "";;
print_endline "========================================";;
print_endline "  Level 6: 高阶函数——用函数操作函数";;
print_endline "========================================";;
print_newline ();;

(* List.map —— 对每个元素应用函数 *)
List.map (fun x -> x * 2) [1; 2; 3];;

(* List.filter —— 筛选 *)
List.filter (fun x -> x mod 2 = 0) [1;2;3;4;5;6];;

(* List.iter —— 副作用迭代 *)
List.iter (fun x -> Printf.printf "%d " x) [1;2;3];;
print_newline ();;

(* --- fold_left: 最强大的列表函数 --- *)
(* 从左到右累计：f (f (f init x1) x2) x3 *)

List.fold_left (+) 0 [1;2;3;4];;            (* (((0+1)+2)+3)+4 = 10 *)
List.fold_left ( * ) 1 [1;2;3];;             (* 6 *)

(* 用 fold_left 实现反转 *)
List.fold_left (fun acc x -> x :: acc) [] [1;2;3];;

(* 自己实现深入理解 *)
let rec fold_left f init lst =
  match lst with
  | [] -> init
  | h :: t -> fold_left f (f init h) t
;;
fold_left (+) 0 [1;2;3];;

(* 用高阶函数组合出专用函数 *)
let sum lst = List.fold_left (+) 0 lst;;
let len lst = List.fold_left (fun acc _ -> acc + 1) 0 lst;;
let contains x lst = List.fold_left (fun acc y -> acc || y = x) false lst;;

sum [1;2;3;4;5];;
len [1;2;3];;
contains 3 [1;2;3;4];;
contains 10 [1;2;3;4];;

(* ==================== Level 7: 模块系统 ==================== *)

print_endline "";;
print_endline "========================================";;
print_endline "  Level 7: 模块系统";;
print_endline "========================================";;
print_newline ();;

(* 最简单的模块 *)
module IntSet = struct
  type t = int list
  let empty = []
  let add x s = if List.mem x s then s else x :: s
  let mem = List.mem
end;;

IntSet.add 3 IntSet.empty;;
IntSet.mem 3 (IntSet.add 3 IntSet.empty);;

(* 用签名隐藏实现细节 *)
module type STACK = sig
  type 'a t
  val empty : 'a t
  val push  : 'a -> 'a t -> 'a t
  val pop   : 'a t -> 'a option * 'a t
end;;

module ListStack : STACK = struct
  type 'a t = 'a list
  let empty = []
  let push x s = x :: s
  let pop = function
    | [] -> (None, [])
    | h :: t -> (Some h, t)
end;;

ListStack.push 1 (ListStack.push 2 ListStack.empty);;
ListStack.pop (ListStack.push 1 ListStack.empty);;

(* ==================== Level 8: 综合项目——表达式求值器 ==================== *)

print_endline "";;
print_endline "========================================";;
print_endline "  Level 8: 综合项目——表达式求值器";;
print_endline "========================================";;
print_endline "（用前 7 级所有知识构造一个小解释器）";;
print_newline ();;

(* ---- 第 1 步：定义 AST (ADT) ---- *)
type expr =
  | Int of int
  | Add of expr * expr
  | Sub of expr * expr
  | Mul of expr * expr
  | Div of expr * expr
;;

(* ---- 第 2 步：求值（递归 + 模式匹配 + Option 安全） ---- *)
let rec eval = function
  | Int n -> Some n
  | Add (a, b) -> (match eval a, eval b with Some x, Some y -> Some (x + y) | _ -> None)
  | Sub (a, b) -> (match eval a, eval b with Some x, Some y -> Some (x - y) | _ -> None)
  | Mul (a, b) -> (match eval a, eval b with Some x, Some y -> Some (x * y) | _ -> None)
  | Div (a, b) -> (match eval a, eval b with Some _, Some 0 -> None | Some x, Some y -> Some (x / y) | _ -> None)
;;

(* ---- 第 3 步：漂亮打印（递归） ---- *)
let rec string_of_expr = function
  | Int n -> string_of_int n
  | Add (a, b) -> "(" ^ string_of_expr a ^ " + " ^ string_of_expr b ^ ")"
  | Sub (a, b) -> "(" ^ string_of_expr a ^ " - " ^ string_of_expr b ^ ")"
  | Mul (a, b) -> "(" ^ string_of_expr a ^ " * " ^ string_of_expr b ^ ")"
  | Div (a, b) -> "(" ^ string_of_expr a ^ " / " ^ string_of_expr b ^ ")"
;;

(* ---- 第 4 步：测试 ---- *)
let test e =
  match eval e with
  | Some n -> Printf.printf "%s = %d\n" (string_of_expr e) n
  | None -> Printf.printf "%s = error\n" (string_of_expr e)
;;

test (Add (Int 3, Mul (Int 4, Int 5)));;   (* 3 + 4*5 = 23 *)
test (Div (Int 10, Int 0));;               (* 10/0 = error *)
test (Mul (Add (Int 2, Int 3), Sub (Int 10, Int 4)));;  (* (2+3)*(10-4) = 30 *)

(* ==================== 总结 ==================== *)

print_endline "";;
print_endline "========================================";;
print_endline "  8 级复习完成 ✅";;
print_endline "========================================";;
print_endline "  现在可以看项目中的教程了：";;
print_endline "    tutorial1/ —— 列表操作练习";;
print_endline "    tutorial2/ —— 手写 fold 与柯里化";;
print_endline "    tutorial3/ —— 模块/函子/可变状态";;
print_endline "    tutorial4/3/—— lex+yacc + 求值器";;
print_endline "    tutorial5/ —— SimPL 解释器（含 Lambda）";;
print_endline "========================================";;
print_newline ();;
print_endline "▶ 在 utop 中逐行运行效果最佳！";;
print_endline "▶ 也可以用 cat 复习/复习路线.ml | ocaml";;
print_endline "========================================";;
