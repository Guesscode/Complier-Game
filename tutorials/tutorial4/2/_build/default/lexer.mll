{
  type token =
    | INT of int
    | PLUS
    | MINUS
    | TIMES
    | DIVIDE
    | LPAREN
    | RPAREN
    | EOF

  let string_of_token t =
    match t with
    | INT n -> Printf.sprintf "INT(%d)" n
    | PLUS -> "PLUS"
    | MINUS -> "MINUS"
    | TIMES -> "TIMES"
    | DIVIDE -> "DIVIDE"
    | LPAREN -> "LPAREN"
    | RPAREN -> "RPAREN"
    | EOF -> "EOF"
}

let digit = ['0'-'9']
let whitespace = [' ' '\t' '\n' '\r']

rule tokenize = parse
| whitespace+  { tokenize lexbuf }
| digit+       { INT (int_of_string (Lexing.lexeme lexbuf)) }
| '+'          { PLUS }
| '-'          { MINUS }
| '*'          { TIMES }
| '/'          { DIVIDE }
| '('          { LPAREN }
| ')'          { RPAREN }
| eof          { EOF }
