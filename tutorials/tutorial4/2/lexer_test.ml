let rec print_tokens lexbuf =
  let tok = Lexer.tokenize lexbuf in
  let str = Lexer.string_of_token tok in
  print_endline str;
  match tok with
  | Lexer.EOF -> ()
  | _ -> print_tokens lexbuf

let () =
  match Array.length Sys.argv with
  | 1 ->
      (* 交互模式：逐行读入并分析 *)
      print_string "Enter an expression (Ctrl+D to exit):\n";
      let rec repl () =
        try
          print_string "> ";
          flush stdout;
          let line = input_line stdin in
          let lexbuf = Lexing.from_string line in
          print_tokens lexbuf;
          print_newline ();
          repl ()
        with End_of_file -> print_endline "bye!"
      in
      repl ()
  | _ ->
      (* 命令行参数模式 *)
      let expr = Sys.argv.(1) in
      Printf.printf "Input: %s\n" expr;
      let lexbuf = Lexing.from_string expr in
      print_tokens lexbuf
