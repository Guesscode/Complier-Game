let rec lt lst =
  match lst with
  |[]->failwith "list is empty"
  |[x]->failwith "list length is shorter than 2"
  |[x;y]->[x;y]
  |h::t->lt t
in let i = List.map int_of_string(String.split_on_char ' ' (input_line stdin)) in
List.iter (fun x -> Printf.printf "%d " x) (lt i )