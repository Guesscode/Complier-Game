let n = 20
let rec fib n = 
  match n with
  | 1 -> 1
  | 2 -> 1
  | _ -> fib(n-1) + fib(n - 2)

  