{
  open Parser
}

rule token = parse
  | [' ' '\t' '\n'] { token lexbuf }
  | "true" { TRUE }
  | "false" { FALSE }
  | "if" { IF }
  | "then" { THEN }
  | "else" { ELSE }
  | "0" { ZERO }
  | "succ" { SUCC }
  | "pred" { PRED }
  | "iszero" { ISZERO }
  | '(' { LPAREN }
  | ')' { RPAREN }
  | eof { EOF }
  | _ { failwith ("Unknown char: " ^ String.make 1 (Lexing.lexeme_char lexbuf 0)) }