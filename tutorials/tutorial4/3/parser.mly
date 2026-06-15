%{
  open Ast
%}

%token TRUE FALSE IF THEN ELSE ZERO SUCC PRED ISZERO LPAREN RPAREN EOF

%start <Ast.term> main
%type <Ast.term> term

%%

main:
  | term EOF { $1 }

term:
  | TRUE { True }
  | FALSE { False }
  | ZERO { Zero }
  | IF term THEN term ELSE term { If ($2, $4, $6) }
  | SUCC term { Succ $2 }
  | PRED term { Pred $2 }
  | ISZERO term { IsZero $2 }
  | LPAREN term RPAREN { $2 }