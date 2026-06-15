 (* OCaml 函数 *)
    fun x -> x + 1
    ↑       ↑
    v       body
    
    (* 在 AST 里的表示 *)
    Lambda ("x", Binop (Add, Var "x", Int 1))


 (* OCaml 函数调用 *)
    (fun x -> x + 1) 42
    ↑                ↑
    e1               e2
    
    (* 在 AST 里的表示 *)
    App (Lambda ("x", Binop (Add, Var "x", Int 1)), Int 42)