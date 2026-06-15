(* 求值器 *)
let rec eval = function
  | Ast.True -> Ast.True
  | Ast.False -> Ast.False
  | Ast.Zero -> Ast.Zero
  | Ast.Succ t -> Ast.Succ (eval t)
  | Ast.Pred t -> (
      match eval t with
      | Ast.Zero -> Ast.Zero
      | Ast.Succ n -> n
      | _ -> failwith "pred: not a number")
  | Ast.IsZero t -> (
      match eval t with
      | Ast.Zero -> Ast.True
      | Ast.Succ _ -> Ast.False
      | _ -> failwith "iszero: not a number")
  | Ast.If (c, t, f) -> (
      match eval c with
      | Ast.True -> eval t
      | Ast.False -> eval f
      | _ -> failwith "if: condition not a boolean")

let rec string_of_term = function
  | Ast.True -> "true"
  | Ast.False -> "false"
  | Ast.Zero -> "0"
  | Ast.Succ t -> "succ(" ^ string_of_term t ^ ")"
  | Ast.Pred t -> "pred(" ^ string_of_term t ^ ")"
  | Ast.IsZero t -> "iszero(" ^ string_of_term t ^ ")"
  | Ast.If (c, t, f) ->
      "if "
      ^ string_of_term c
      ^ " then "
      ^ string_of_term t
      ^ " else "
      ^ string_of_term f

let () =
  try
    let input =
      if Array.length Sys.argv >= 2 then Sys.argv.(1)
      else
        let () = print_string "> " in
        let () = flush stdout in
        read_line ()
    in
    let lexbuf = Lexing.from_string input in
    let result = Parser.main Lexer.token lexbuf in
    Printf.printf "%s\n" (string_of_term (eval result))
  with
  | Failure msg -> Printf.eprintf "Error: %s\n" msg
  | Parsing.Parse_error -> Printf.eprintf "Parse error\n"
