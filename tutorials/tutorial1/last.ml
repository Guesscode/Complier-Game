let rec last lst =
  match lst with
  | head::[] -> head
  | head::tail -> last tail
  | [] -> failwith "empty list"

let () =
  let l = List.map int_of_string(String.split_on_char ' ' (input_line stdin)) in 
  Printf.printf "%d" (last l)