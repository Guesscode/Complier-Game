(* ============================================ *)
(*  第 4 关：列表与模式匹配 — 答题卡 ★        *)
(*  把下面的 ___ 替换成正确的代码              *)
(* ============================================ *)


(* === 4c === *)
(* 填空：求列表元素之和 [1;2;3;4;5] *)
let rec sum_list = function
  | [] -> 0
  | hd :: tl -> hd + sum_list tl
let () = print_int (sum_list [1;2;3;4;5])


(* === 4d === *)
(* 填空：返回列表最后一个元素 [10;20;30] *)
let rec last = function
  | [] -> failwith "empty"
  | [x] -> x
  | _ :: tl -> last tl
let () = print_int (last [10; 20; 30])


(* === 4e === *)
(* 填空：拼接两个列表，[1;2] 和 [3;4] *)
let rec append l1 l2 = match l1 with
  | [] -> l2
  | hd :: tl -> hd :: append tl l2
let () = List.iter (fun x -> print_int x; print_string " ") (append [1;2] [3;4])
