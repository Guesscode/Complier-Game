(* type entry = {action:string;amt:int} *)

type entry = Withdraw of int | Deposit of int

type bank_account = {
  id : int;
  owner : string;
  mutable balance : int;
  mutable list : entry list;
}

let withdraw account amt = 
  if amt < 0 then failwith "InvalidDeposit"
  else if amt > account.balance then failwith "InsufficientFunds"
  else account.balance <- (account.balance - amt)

let deposit account amt = 
  if amt < 0 then failwith "InvalidDeposit"
  else (account.balance <- (account.balance + amt);account.list <- {action = "deposit";amt = amt}::account.list)

let get_balance account = account.balance

let print_entry entry = Printf.printf "%d %s\n" entry.amt entry.action

let rec print_list lst = 
  match lst with
  |[] -> failwith "no transaction has been record"
  |[x] -> print_entry x
  |hd :: tl -> (print_entry hd;print_list tl)

let print_transaction account = print_list account.list
