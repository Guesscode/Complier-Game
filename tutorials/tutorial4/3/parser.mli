
(* The type of tokens. *)

type token = 
  | ZERO
  | TRUE
  | THEN
  | SUCC
  | RPAREN
  | PRED
  | LPAREN
  | ISZERO
  | IF
  | FALSE
  | EOF
  | ELSE

(* This exception is raised by the monolithic API functions. *)

exception Error

(* The monolithic API. *)

val main: (Lexing.lexbuf -> token) -> Lexing.lexbuf -> (Ast.term)
