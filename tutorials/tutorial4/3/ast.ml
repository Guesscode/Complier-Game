(* 抽象语法树节点 *)
type term =
  | True
  | False
  | Zero
  | If of term * term * term
  | Succ of term
  | Pred of term
  | IsZero of term