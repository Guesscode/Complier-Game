let rec nth n lst = 
  if(n==0)then List.hd lst else 
    match lst with
    |[]->failwith "None"
    |h::t->nth (n-1) t
  in let list = List.map int_of_string(String.split_on_char ' ' (input_line stdin)) in
  Printf.printf "%d " (nth 3 list)