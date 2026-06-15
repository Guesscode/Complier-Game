%{
    open Ast
%}

%token <int> INT
%token <string> IDENT
%token TRUE FALSE
%token IF THEN ELSE
%token LET IN EQ
%token FUN ARROW
%token PLUS MINUS TIMES DIV LEQ EOF
%token LPAREN RPAREN

(* Precedence: lowest first *)
%nonassoc IF THEN ELSE LET FUN ARROW
%left LEQ
%left PLUS MINUS
%left TIMES DIV
(* application has highest precedence *)

%start main
%type <Ast.expr> main
%%

main:
    expr EOF { $1 }
;

expr:
    | IF expr THEN expr ELSE expr { If ($2, $4, $6) }
    | LET IDENT EQ expr IN expr { Let ($2, $4, $6) }
    | FUN IDENT ARROW expr { Lambda ($2, $4) }
    | cmp_expr { $1 }
;

cmp_expr:
    | add_expr LEQ add_expr { Binop (Leq, $1, $3) }
    | add_expr { $1 }
;

add_expr:
    | mul_expr PLUS mul_expr { Binop (Add, $1, $3) }
    | mul_expr MINUS mul_expr { Binop (Sub, $1, $3) }
    | mul_expr { $1 }
;

mul_expr:
    | app_expr TIMES app_expr { Binop (Mul, $1, $3) }
    | app_expr DIV app_expr { Binop (Div, $1, $3) }
    | app_expr { $1 }
;

app_expr:
    | app_expr simple_expr { App ($1, $2) }
    | simple_expr { $1 }
;

simple_expr:
    | INT { Int $1 }
    | TRUE { Bool true }
    | FALSE { Bool false }
    | IDENT { Var $1 }
    | LPAREN expr RPAREN { $2 }
;
