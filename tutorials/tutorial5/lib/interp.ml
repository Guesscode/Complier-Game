open Ast

let rec string_of_expr (e : expr) : string =
  match e with
  | Int n -> Printf.sprintf "Int %d" n
  | Bool b -> if b then "Bool true" else "Bool false"
  | Var x -> Printf.sprintf "Var \"%s\"" x
  | Binop (binop, e1, e2) ->
    let binop_str =
      match binop with
      | Add -> "Add" | Sub -> "Sub"
      | Mul -> "Mul" | Div -> "Div"
      | Leq -> "Leq"
    in
    Printf.sprintf "Binop (%s, %s, %s)" binop_str (string_of_expr e1) (string_of_expr e2)
  | If (e1, e2, e3) ->
    Printf.sprintf "If (%s, %s, %s)" (string_of_expr e1) (string_of_expr e2) (string_of_expr e3)
  | Let (x, e1, e2) ->
    Printf.sprintf "Let (\"%s\", %s, %s)" x (string_of_expr e1) (string_of_expr e2)
  | Lambda (x, e) ->
    Printf.sprintf "Lambda (\"%s\", %s)" x (string_of_expr e)
  | App (e1, e2) ->
    Printf.sprintf "App (%s, %s)" (string_of_expr e1) (string_of_expr e2)

let parse s : expr =
  let lexbuf = Lexing.from_string s in
  let ast = Parser.main Lexer.read lexbuf in
  ast

(* --- free variables and capture-avoiding substitution --- *)

module SSet = Set.Make (String)

let rec fvs (e : expr) : SSet.t = match e with
  | Int _ | Bool _ -> SSet.empty
  | Var x -> SSet.singleton x
  | Binop (_, e1, e2) -> SSet.union (fvs e1) (fvs e2)
  | If (e1, e2, e3) -> SSet.union (fvs e1) (SSet.union (fvs e2) (fvs e3))
  | Let (x, e1, e2) -> SSet.union (fvs e1) (SSet.remove x (fvs e2))
  | Lambda (x, body) -> SSet.remove x (fvs body)
  | App (e1, e2) -> SSet.union (fvs e1) (fvs e2)

let fresh_counter = ref 0

let fresh_name (base : string) : string =
  incr fresh_counter;
  base ^ string_of_int !fresh_counter

let rec rename (old : string) (new_ : string) (e : expr) : expr = match e with
  | Int _ | Bool _ -> e
  | Var x -> if x = old then Var new_ else e
  | Binop (binop, e1, e2) -> Binop (binop, rename old new_ e1, rename old new_ e2)
  | If (e1, e2, e3) -> If (rename old new_ e1, rename old new_ e2, rename old new_ e3)
  | Let (x, e1, e2) ->
    if x = old then
      Let (x, rename old new_ e1, e2)
    else
      Let (x, rename old new_ e1, rename old new_ e2)
  | Lambda (x, body) ->
    if x = old then Lambda (x, body)
    else Lambda (x, rename old new_ body)
  | App (e1, e2) -> App (rename old new_ e1, rename old new_ e2)

let rec subst (x : string) (s : expr) (e : expr) : expr = match e with
  | Int _ | Bool _ -> e
  | Var y -> if x = y then s else e
  | Binop (binop, e1, e2) -> Binop (binop, subst x s e1, subst x s e2)
  | If (e1, e2, e3) -> If (subst x s e1, subst x s e2, subst x s e3)
  | Let (y, e1, e2) ->
    if x = y then
      Let (y, subst x s e1, e2)
    else if not (SSet.mem y (fvs s)) then
      Let (y, subst x s e1, subst x s e2)
    else
      let z = fresh_name y in
      Let (z, subst x s e1, subst x s (rename y z e2))
  | Lambda (y, body) ->
    if x = y then
      Lambda (y, body)
    else if not (SSet.mem y (fvs s)) then
      Lambda (y, subst x s body)
    else
      let z = fresh_name y in
      Lambda (z, subst x s (rename y z body))
  | App (e1, e2) -> App (subst x s e1, subst x s e2)

(* --- small-step semantics --- *)

let is_value : expr -> bool = function
  | Int _ | Bool _ | Lambda _ | Var _ -> true
  | Binop _ | If _ | Let _ | App _ -> false

let rec step : expr -> expr = function
  | Int _ -> failwith "Does not step on a number"
  | Bool _ -> failwith "Does not step on a boolean"
  | Var _ -> failwith "Does not step on a variable"
  | Lambda _ -> failwith "Does not step on a lambda"

  (* binop *)
  | Binop (binop, e1, e2) when is_value e1 && is_value e2 ->
    step_binop binop e1 e2
  | Binop (binop, e1, e2) when is_value e1 -> Binop (binop, e1, step e2)
  | Binop (binop, e1, e2) -> Binop (binop, step e1, e2)

  (* if *)
  | If (Bool true, e2, _) -> e2
  | If (Bool false, _, e3) -> e3
  | If (e1, e2, e3) -> If (step e1, e2, e3)

  (* let *)
  | Let (x, e1, e2) when is_value e1 -> subst x e1 e2
  | Let (x, e1, e2) -> Let (x, step e1, e2)

  (* application — call-by-value *)
  | App (Lambda (x, body), e2) when is_value e2 -> subst x e2 body
  | App (e1, e2) when is_value e1 -> App (e1, step e2)
  | App (e1, e2) -> App (step e1, e2)

and step_binop binop v1 v2 = match binop, v1, v2 with
  | Add, Int a, Int b -> Int (a + b)
  | Sub, Int a, Int b -> Int (a - b)
  | Mul, Int a, Int b -> Int (a * b)
  | Div, Int a, Int b when b <> 0 -> Int (a / b)
  | Div, Int _, Int 0 -> failwith "Division by zero"
  | Leq, Int a, Int b -> Bool (a <= b)
  | _ -> failwith "Operator and operand type mismatch"

let rec eval (e : expr) : expr =
  if is_value e then e else
    e |> step |> eval

let interp (s : string) : string =
  s |> parse |> eval |> string_of_expr

(* --- big-step semantics --- *)

let rec eval_big (e : expr) : expr = match e with
  | Int _ | Bool _ | Lambda _ | Var _ -> e
  | Binop (binop, e1, e2) -> eval_bop binop e1 e2
  | If (e1, e2, e3) ->
    (match eval_big e1 with
     | Bool true -> eval_big e2
     | Bool false -> eval_big e3
     | _ -> failwith "If condition is not a boolean")
  | Let (x, e1, e2) -> eval_big (subst x (eval_big e1) e2)
  | App (e1, e2) ->
    (match eval_big e1 with
     | Lambda (x, body) -> eval_big (subst x (eval_big e2) body)
     | _ -> failwith "Application of non-function")

and eval_bop binop e1 e2 = match binop, eval_big e1, eval_big e2 with
  | Add, Int a, Int b -> Int (a + b)
  | Sub, Int a, Int b -> Int (a - b)
  | Mul, Int a, Int b -> Int (a * b)
  | Div, Int a, Int b when b <> 0 -> Int (a / b)
  | Div, Int _, Int 0 -> failwith "Division by zero"
  | Leq, Int a, Int b -> Bool (a <= b)
  | _ -> failwith "Operator and operand type mismatch"

let interp_big (s : string) : string =
  s |> parse |> eval_big |> string_of_expr
