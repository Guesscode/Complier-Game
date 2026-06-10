(* ============================================ *)
(*  第 6 关：高阶函数 — 答题卡 (OJ)           *)
(*  自己写完整代码，完成题目要求               *)
(* ============================================ *)


(* === 6c === *)
(* 题目：用 List.filter 选出 [1;2;3;4;5;6] 中的所有偶数 *)
(* 提示：List.filter (fun x -> x mod 2 = 0) *)
(* 预期输出：2 4 6 *)

let () =
  let evens = List.filter (fun x -> x mod 2 = 0) [1;2;3;4;5;6] in
  List.iter (fun x -> print_int x; print_string " ") evens


(* === 6d === *)
(* 题目：用 fold_left 实现反转列表 [1;2;3] *)
(* 提示：fold_left (fun acc x -> x :: acc) [] *)
(* 预期输出：3 2 1 *)
let () =
  let rev = List.fold_left(fun acc x -> x :: acc)[][1;2;3] in
  List.iter (fun x -> print_int x; print_string " ") rev

