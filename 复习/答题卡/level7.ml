(* ============================================ *)
(*  第 7 关：模块系统 — 答题卡 (OJ)            *)
(* ============================================ *)


(* === 7b === *)
(* 题目：定义 IntSet 模块                    *)
(* 要求：                                      *)
(*   - 模块内有 empty（空集合）               *)
(*   - 模块内有 add（添加元素，不重复）       *)
(*   - 模块内有 mem（判断是否在集合中）       *)
(* 预期输出：3                                *)

module IntSet = struct
  type t = int list
  let empty = []
  let add x s = if List.mem x s then s else x :: s
  let mem = List.mem
end

let () =
  let s = IntSet.add 3 IntSet.empty in
  List.iter (fun x -> print_int x; print_string " ") s
