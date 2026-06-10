(* ============================================ *)
(*  实践挑战 — 答题卡                          *)
(*  把 ___ 替换成正确的代码                    *)
(* ============================================ *)


(* === p1a === *)
(* 实现 length，返回列表长度 *)
let rec length = function
  | [] -> 0
  | _ :: tl -> 1 + length tl
let () = print_int (length [1;2;3;4])


(* === p1b === *)
(* 实现 reverse，反转列表 *)
let rec reverse = function
  | [] -> []
  | hd :: tl -> reverse tl @ [hd]
let () = List.iter (fun x -> print_int x; print_string " ") (reverse [1;2;3])


(* === p2a === *)
(* 实现 is_palindrome，判断是否回文 *)
let is_palindrome lst = lst = List.rev lst
let () = print_string (string_of_bool (is_palindrome [1;2;1]))


(* === p2b === *)
(* 实现 duplicate，每个元素复制两份 *)
let rec duplicate = function
  | [] -> []
  | hd :: tl -> hd :: hd :: duplicate tl
let () = List.iter (fun x -> print_int x; print_string " ") (duplicate [1;2;3])


(* === p2c === *)
(* 实现 compress，去掉相邻重复 *)
let rec compress = function
  | [] | [_] as lst -> lst
  | hd :: (hd2 :: _ as tl) -> if hd = hd2 then compress tl else hd :: compress tl
let () = List.iter (fun x -> print_int x; print_string " ") (compress [1;1;2;3;3;3])


(* === p3a === *)
(* 实现 gcd，最大公约数 *)
let rec gcd a b = if b = 0 then a else gcd b (a mod b)
let () = print_int (gcd 12 8)


(* === p3b === *)
(* 实现 is_prime，判断质数 *)
let is_prime n =
  if n < 2 then false
  else
    let rec check i = i * i > n || (n mod i <> 0 && check (i + 1)) in
    check 2
let () = print_string (string_of_bool (is_prime 7))
