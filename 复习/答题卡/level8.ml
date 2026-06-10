(* ============================================ *)
(*  第 8 关：表达式求值器 — 答题卡 (OJ)        *)
(*  用全部知识写一个小解释器                   *)
(* ============================================ *)


(* === 8a === *)
(* 定义 expr 和 eval，计算 Add(Int 3, Mul(Int 4, Int 5)) *)
(* 预期输出：23 *)

type expr =
  | Int of int
  | Add of expr * expr
  | Mul of expr * expr

let rec eval = function
  | Int n -> n
  | Add (a, b) -> eval a + eval b
  | Mul (a, b) -> eval a * eval b

let () = print_int (eval (Add (Int 3, Mul (Int 4, Int 5))))


(* === 8b === *)
(* 添加除法 Div，除零返回 error *)
(* 预期输出：error *)

type expr =
  | Int of int
  | Add of expr * expr
  | Sub of expr * expr
  | Mul of expr * expr
  | Div of expr * expr

let rec eval = function
  | Int n -> Some n
  | Add (a,b) -> (match eval a, eval b with Some x, Some y -> Some (x+y) | _ -> None)
  | Sub (a,b) -> (match eval a, eval b with Some x, Some y -> Some (x-y) | _ -> None)
  | Mul (a,b) -> (match eval a, eval b with Some x, Some y -> Some (x*y) | _ -> None)
  | Div (a,b) -> (match eval a, eval b with Some _, Some 0 -> None | Some x, Some y -> Some (x/y) | _ -> None)

let show = function Some n -> string_of_int n | None -> "error"
let () = print_string (show (eval (Div (Int 10, Int 0))))


(* === 8c === *)
(* 写 string_of_expr，打印 (3 + (4 * 5)) *)

type expr =
  | Int of int
  | Add of expr * expr
  | Mul of expr * expr

let rec string_of_expr = function
  | Int n -> string_of_int n
  | Add (a,b) -> "(" ^ string_of_expr a ^ " + " ^ string_of_expr b ^ ")"
  | Mul (a,b) -> "(" ^ string_of_expr a ^ " * " ^ string_of_expr b ^ ")"

let () = print_string (string_of_expr (Add (Int 3, Mul (Int 4, Int 5))))
