(* ============================================ *)
(*  第 3 关：递归与条件 — 答题卡               *)
(*  把下面的 ___ 替换成正确的代码              *)
(* ============================================ *)


(* === 3b === *)
(* 填空：递归求 n 的阶乘，求 factorial 5 *)
let rec factorial n =
  if n = 0 then 1
  else n * factorial (n - 1)
let () = print_int (factorial 5)


(* === 3d === *)
(* 填空：返回两个数中较大的，求 max 7 3 *)
let max a b = if a > b then a else b
let () = print_int (max 7 3)


(* === 3e === *)
(* 填空：递归求 1+2+...+n，求 sum 10 *)
let rec sum n =
  if n = 0 then 0
  else n + sum (n - 1)
let () = print_int (sum 10)
