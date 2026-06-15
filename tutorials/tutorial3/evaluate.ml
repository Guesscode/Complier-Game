type expr = 
|Const of int
|Add of expr * expr
|Sub of expr * expr
|Mul of expr * expr
|Div of expr * expr

(* 求值函数，返回 int option *)
let rec eval = function
  | Const n -> Some n
  | Add (e1,e2) -> (
    match eval e1,eval e2 with
    | Some a,Some b -> Some(a + b)
    | _ -> None
  )
  | Sub (e1, e2) -> (
      match eval e1, eval e2 with
      | Some a, Some b -> Some (a - b)
      | _ -> None
    )
  | Mul (e1, e2) -> (
      match eval e1, eval e2 with
      | Some a, Some b -> Some (a * b)
      | _ -> None
    )
  | Div (e1, e2) -> (
      match eval e1, eval e2 with
      | Some a, Some 0 -> None  (* 除零 *)
      | Some a, Some b -> Some (a / b)  (* OCaml 中 / 是整数除法 *)
      | _ -> None
    )


let expr1 = Mul (Div (Const 2, Const 1),Add(Const 3,Const 9))
let expr2 = Div (Const 5, Const 0)   (* 5 / 0 → None *)

let () =
  match eval expr1 with
  | Some n -> Printf.printf "Result: %d\n" n
  | None -> print_string "Error: division by zero or other error\n"