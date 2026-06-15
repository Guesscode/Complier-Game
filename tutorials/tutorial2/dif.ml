let rec diff list = 
  let rec aux acc list =
  match list with
  |[]->failwith "list is empty"
  |[x]->List.rev acc
  |h::d->aux ((h - List.hd d)::acc) d
  in
  aux [] list