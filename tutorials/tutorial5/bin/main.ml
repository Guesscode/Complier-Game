open Interpreterlib
  
let () =
  let filename = if Array.length Sys.argv > 1 then Sys.argv.(1) else "test/simpl_test1.in" in
  let in_channel = open_in filename in
  let file_content = really_input_string in_channel (in_channel_length in_channel) in
  close_in in_channel;

  let res = Interp.interp file_content in
  Printf.printf "Result of interpreting %s:\n%s\n\n" filename res;

  let res = Interp.interp_big file_content in
  Printf.printf "Result of interpreting %s with big-step model:\n%s\n\n" filename res;
