let rec f list =
  match list with
  | [] -> 1
  | head::tail -> head * f tail

let () =
  let l = List.map int_of_string (String.split_on_char ' ' (input_line stdin)) in
  Printf.printf "乘积: %d\n" (f l);