module type jingling = sig
 (* 名称 *)
 val name : string
 (* 生命值 *)
 val hp : int ref
 (* 攻击力 *)
 val attack : int
 (* 收到攻击时减少生命值，减少的数量应该是对方宝可梦的攻击力 *)
 val take_damage : int -> unit
end

module Dimo : jingling = struct
   let name = "Dimo"
   let hp = ref 80
   let attack = 40
   let take_damage damage =
     hp := !hp - damage
end

(* let a = function c d -> .....*)

module Battle : functor (P1 : jingling) (P2 : jingling) -> sig
 val fight : unit -> unit
 val print_winner : unit -> unit
end = functor (P1 : jingling) (P2 : jingling) -> struct
 let fight () =
   while !(P1.hp) > 0 && !(P2.hp) > 0 do
     P1.take_damage P2.attack;
     P2.take_damage P1.attack
   done

 let print_winner () =
   if !(P1.hp) > 0 then
     Printf.printf "%s wins!\n" P1.name
   else if !(P2.hp) > 0 then
     Printf.printf "%s wins!\n" P2.name
   else
     print_string "It's a tie!\n"
end