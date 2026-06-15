let rec f list add = 
  match list with
  |[]->add
  |h::t->f t add + h



