let rec last_two lst =
  match lst with
  |[]->failwith "empty list"
  | [x] -> None
  | [x; y] -> Some(x,y)
  | _::t -> last_two t

let () = 
  let i = List.map int_of_string (String.split_on_char ' ' (input_line stdin)) in
  match last_two i with
  | Some (x, y) -> Printf.printf "%d %d\n" x y
  | None -> Printf.printf "List too short\n"