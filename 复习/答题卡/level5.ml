(* ============================================ *)
(*  第 5 关：Option 与自定义类型 — 答题卡     *)
(*  把下面的 ___ 替换成正确的代码              *)
(* ============================================ *)


(* === 5b === *)
(* 填空：返回列表首元素，空列表返回 None *)
let head_opt = function
  | [] -> ___
  | hd :: _ -> ___ hd
(* 以下代码用来打印结果 *)
let show = function Some n -> string_of_int n | None -> "None"
let () = print_string (show (head_opt [1;2;3]))


(* === 5c === *)
(* 填空：定义 shape 类型和 area 函数，算 Circle 2.0 的面积 *)
type shape =
  | Circle of float
  | Rectangle of float * float

let area = function
  | Circle r -> 3.14159 *. r ___. r
  | Rectangle (w, h) -> w ___. h
let () = print_float (area (Circle 2.0))
