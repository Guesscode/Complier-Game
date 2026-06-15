let rec count123 list =
  let rec aux acc list =
    match list with 
    |1::t->aux (1::acc) t
    |2::t->if(List.hd acc == 1)then aux (2::acc) t else aux [] t
    |3::t->if(List.hd acc == 2)then 1 + aux [] t else aux [] t
    |_::t->aux [] t
    |[]->0
  in 
  print_int (aux [] list)
;;

  