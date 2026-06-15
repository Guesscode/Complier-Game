(* 文发：
   E -> aAB | bB
   A -> aB | b
   B -> bA | a
*)

type result = Success of char list | Fail

let rec parse_E = function
  | 'a' :: rest -> (match parse_A rest with
      | Success rest' -> parse_B rest'
      | Fail -> Fail)
  | 'b' :: rest -> parse_B rest
  | _ -> Fail

and parse_A = function
  | 'a' :: rest -> parse_B rest
  | 'b' :: rest -> Success rest
  | _ -> Fail

and parse_B = function
  | 'b' :: rest -> parse_A rest
  | 'a' :: rest -> Success rest
  | _ -> Fail

let explode s =
  let rec go i acc =
    if i < 0 then acc else go (i - 1) (s.[i] :: acc)
  in
  go (String.length s - 1) []

let recognize input =
  match parse_E (explode input) with
  | Success [] -> "success"
  | _ -> "fail"

let () =
  let input =
    if Array.length Sys.argv >= 2 then Sys.argv.(1)
    else
      let () = print_string "Enter a string: " in
      let () = flush stdout in
      read_line ()
  in
  Printf.printf "%s -> %s\n" input (recognize input)
