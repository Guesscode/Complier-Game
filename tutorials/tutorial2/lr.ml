(*思路是用初始值 返回一个map函数*)
let rec fold_left f ini list =
  let rec aux acc list =
    match list with
    |[] -> acc 
    |h::t -> aux (f acc h) t
  in
  aux ini list;;
    

  let rec fold_right f ini list = 
   match list with
   |[]->ini
   |h::d-> f h (fold_right f ini d) 

  (* 折叠函数实现 *)
let rec fold_left f ini list =
  let rec aux acc list =
    match list with
    | [] -> acc
    | h::t -> aux (f acc h) t
  in
  aux ini list

let rec fold_right f list ini =
  match list with
  | [] -> ini
  | h::t -> f h (fold_right f t ini)

(* 测试代码 - 在控制台显示结果 *)
let () =
  let test_list = [1; 2; 3; 4; 5] in
  
  print_endline "=== 测试 fold_left 和 fold_right ===";
  print_string "测试列表: [";
  List.iter (fun x -> print_int x; print_string "; ") test_list;
  print_endline "]";
  print_endline "";
  
  (* 测试1: 求和 *)
  let sum_left = fold_left (+) 0 test_list in
  let sum_right = fold_right (+) test_list 0 in
  print_endline "1. 求和测试:";
  Printf.printf "   fold_left (+) 0 list = %d\n" sum_left;
  Printf.printf "   fold_right (+) list 0 = %d\n" sum_right;
  print_endline "";
  
  (* 测试2: 求积 *)
  let prod_left = fold_left ( * ) 1 test_list in
  let prod_right = fold_right ( * ) test_list 1 in
  print_endline "2. 求积测试:";
  Printf.printf "   fold_left ( * ) 1 list = %d\n" prod_left;
  Printf.printf "   fold_right ( * ) list 1 = %d\n" prod_right;
  print_endline "";
  
  (* 测试3: 连接字符串 *)
  let str_list = ["a"; "b"; "c"; "d"] in
  let concat_left = fold_left (^) "" str_list in
  let concat_right = fold_right (^) str_list "" in
  print_endline "3. 字符串连接测试:";
  print_string "   字符串列表: [";
  List.iter (fun s -> print_string ("\"" ^ s ^ "\"; ")) str_list;
  print_endline "]";
  Printf.printf "   fold_left (^) \"\" list = \"%s\"\n" concat_left;
  Printf.printf "   fold_right (^) list \"\" = \"%s\"\n" concat_right;
  print_endline "";
  
  (* 测试4: 列表反转 *)
  let rev_left = fold_left (fun acc x -> x :: acc) [] test_list in
  let rev_right = fold_right (fun x acc -> x :: acc) test_list [] in
  print_endline "4. 列表反转测试:";
  Printf.printf "   fold_left 反转: [";
  List.iter (fun x -> print_int x; print_string "; ") rev_left;
  print_endline "]";
  Printf.printf "   fold_right 反转: [";
  List.iter (fun x -> print_int x; print_string "; ") rev_right;
  print_endline "]";
  print_endline "";
  
  print_endline "=== 测试完成 ===";