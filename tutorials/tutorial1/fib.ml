let rec f n = 
  if n < 0 then 0
  else if n = 1 then 1 
  else if n = 2 then 1 
  else f (n - 1) + f ( n - 2 );;

let () = let l = int_of_string(input_line stdin) in Printf.printf "fib(%d) = %d\n" l (f l);;

  