# Census kit, pilot J1. 24 prompts written BEFORE the grammar, the semantics or the
# syntax reference were read (only README.md and docs/eval/README.md had been read).
# Each prompt: prose, a signature in words, hidden vectors (args -> expected).
# Expected outputs were written by hand, not produced by a reference solution.
# Families: S = state updated in place, T = text, A = arithmetic at the edges.
import json, sys
MAX = 2**63 - 1
MIN = -2**63
T, F = True, False
P = []
def task(id, fam, prompt, sig, cases, pilot=False):
    P.append(dict(id=id, family=fam, prompt=prompt, signature=sig, pilot=pilot,
                  cases=[dict(args=a, expect=e) for a, e in cases]))

task("sieve_count", "S",
 "Write a function `sieve_count` that returns how many prime numbers are strictly below n.",
 "takes n, a natural number not above 1,000,000; returns a natural number.",
 [([0],0),([1],0),([2],0),([3],1),([10],4),([97],24),([98],25),([100],25),([1000000],78498)], pilot=True)
task("rotate_left", "S",
 "Write a function `rotate_left` that returns the list rotated to the left by k places: the element at position k (counting from 0) becomes the first. k may be larger than the length; rotating an empty list gives an empty list.",
 "takes a list of 64-bit signed integers and a natural number k below 2^63; returns a list of the same integers.",
 [([[1,2,3,4,5],2],[3,4,5,1,2]),([[],3],[]),([[1],100],[1]),([[1,2,3],3],[1,2,3]),([[1,2,3],4],[2,3,1]),([[1,2,3],0],[1,2,3])])
task("apply_swaps", "S",
 "Write a function `apply_swaps` that applies a sequence of swaps to a list and returns the list that results. Each swap is a pair of positions counted from 0; the elements at the two positions change places. Swaps are applied in order. A swap in which either position is outside the list is skipped.",
 "takes a list of 64-bit signed integers and a list of pairs of natural numbers; returns a list of integers.",
 [([[1,2,3],[[0,2]]],[3,2,1]),([[1,2,3],[[0,3]]],[1,2,3]),([[1,2,3],[[0,1],[1,2]]],[2,3,1]),([[],[[0,0]]],[]),
  ([[5,6],[[1,1],[0,1],[0,1],[1,0]]],[6,5]),([[1,2,3,4],[[3,0],[9,1],[2,1]]],[4,3,2,1])], pilot=True)
task("histogram", "S",
 "Write a function `histogram` that counts how often each of the values 0 to 9 occurs in a list. The result has exactly ten entries: entry i is the number of elements equal to i. Elements outside 0 to 9 are ignored.",
 "takes a list of 64-bit signed integers; returns a list of ten natural numbers.",
 [([[0,1,1,9,10,-1,5]],[1,2,0,0,0,1,0,0,0,1]),([[]],[0]*10),([[3,3,3]],[0,0,0,3,0,0,0,0,0,0]),([[MIN,MAX,0]],[1]+[0]*9)])
task("ledger", "S",
 "Write a function `ledger` that applies transfers to accounts and returns the accounts afterwards, in their original order. A transfer moves an amount of cents from one named account to another. Transfers are applied in order. A transfer is skipped, changing nothing, when either name is not an account, when both names are the same, or when the source account holds less than the amount. A transfer of 0 cents is allowed. Account names are unique. Balances stay below 2^62.",
 "takes a list of accounts (each has name, a text, and cents, a natural number) and a list of transfers (each has from, a text; to, a text; cents, a natural number); returns a list of accounts.",
 [([[["a",100],["b",50]],[["a","b",30]]],[["a",70],["b",80]]),
  ([[["a",100],["b",50]],[["a","b",101]]],[["a",100],["b",50]]),
  ([[["a",100],["b",50]],[["a","c",10]]],[["a",100],["b",50]]),
  ([[["a",100],["b",50]],[["a","a",10]]],[["a",100],["b",50]]),
  ([[["a",100],["b",50]],[["a","b",100],["a","b",1],["b","a",150]]],[["a",150],["b",0]]),
  ([[["a",100],["b",50]],[["a","b",0]]],[["a",100],["b",50]]),
  ([[],[["a","b",1]]],[])], pilot=True)
task("life_step", "S",
 "Write a function `life_step` that computes the next generation of Conway's Game of Life on a finite rectangular grid. Cells outside the grid are dead. A live cell with two or three live neighbours (of its eight) stays alive; a dead cell with exactly three live neighbours becomes alive; every other cell is dead. The grid may have no rows.",
 "takes a list of rows, each a list of booleans, all rows of the same length; returns a grid of the same shape.",
 [([[[F,T,F],[F,T,F],[F,T,F]]],[[F,F,F],[T,T,T],[F,F,F]]),([[]],[]),([[[T]]],[[F]]),([[[T,T],[T,T]]],[[T,T],[T,T]]),([[[T,T,T]]],[[F,T,F]])])
task("running_max", "S",
 "Write a function `running_max` that returns a list of the same length in which each element is the largest of the input elements up to and including that position.",
 "takes a list of 64-bit signed integers; returns a list of 64-bit signed integers.",
 [([[3,1,4,1,5]],[3,3,4,4,5]),([[]],[]),([[-5,-7,-2]],[-5,-5,-2]),([[MIN]],[MIN])])
task("rpn", "S",
 "Write a function `rpn` that evaluates an expression in reverse Polish notation. Each token is either a decimal integer, optionally with a leading minus sign, or one of the operators +, - and *. An integer is pushed; an operator takes the two most recent values (the earlier one is the left operand) and pushes the result. The answer is the single value left at the end. The evaluation is an error when an operator finds fewer than two values, when a token is neither an integer nor an operator, or when the number of values left at the end is not exactly one. Every intermediate value fits in 64 bits.",
 "takes a list of texts; returns either a 64-bit signed integer or an error (encoded in the vectors as {\"ok\": n} or \"error\").",
 [([["3","4","+"]],{"ok":7}),([["2","3","4","*","-"]],{"ok":-10}),([[]],"error"),([["1","2"]],"error"),([["+"]],"error"),
  ([["1","x","+"]],"error"),([["-5","3","*"]],{"ok":-15}),([["7"]],{"ok":7}),([["5","1","2","+","4","*","+","3","-"]],{"ok":14})], pilot=True)

task("word_count", "T",
 "Write a function `word_count` that counts the words of a text. A word is a maximal run of characters other than space, tab and newline.",
 "takes a text; returns a natural number.",
 [([""],0),(["  "],0),(["hello"],1),([" a  b\tc\nd "],4)])
task("is_palindrome", "T",
 "Write a function `is_palindrome` that says whether a text reads the same in both directions when only its letters and digits are considered and upper and lower case are treated as equal. The text contains only ASCII characters. A text with no letters or digits is a palindrome.",
 "takes a text; returns a boolean.",
 [([""],T),(["A man, a plan, a canal: Panama"],T),(["ab"],F),(["0P"],F),([".,"],T),(["No lemon, no melon"],T)])
task("caesar", "T",
 "Write a function `caesar` that shifts every ASCII letter of a text k places forward in the alphabet, wrapping around from z to a, and keeping upper and lower case. A negative k shifts backwards. Every other character is left as it is.",
 "takes a text and k, an integer between -1,000,000,000 and 1,000,000,000; returns a text.",
 [(["abc",1],"bcd"),(["xyz",3],"abc"),(["Hello, World!",13],"Uryyb, Jbeyq!"),(["abc",-1],"zab"),(["abc",26],"abc"),(["Az",-27],"Zy"),
  (["abc",1000000000],"mno"),(["abc",-1000000000],"opq"),(["",5],"")], pilot=True)
task("rle", "T",
 "Write a function `rle` that encodes a text by runs: each maximal run of the same letter becomes that letter followed by the length of the run in decimal. Upper and lower case are different letters. The empty text encodes to the empty text.",
 "takes a text made of ASCII letters only; returns a text.",
 [([""],""),(["a"],"a1"),(["aaabcc"],"a3b1c2"),(["aaaaaaaaaaaa"],"a12"),(["abA"],"a1b1A1"),(["aAa"],"a1A1a1")], pilot=True)
task("parse_pairs", "T",
 "Write a function `parse_pairs` that reads settings from a text. Entries are separated by semicolons. An entry is a key, an equals sign and a value; the key ends at the first equals sign, so a value may contain further equals signs. Spaces around the key and around the value are removed. An entry with no equals sign is ignored, and so is an empty entry. The key or the value may be empty. When a key occurs again, the later value replaces the earlier one and the key keeps the position of its first occurrence.",
 "takes a text; returns a list of pairs of texts (key, value), in order of first occurrence of each key.",
 [(["a=1;b=2"],[["a","1"],["b","2"]]),([""],[]),(["a=1;;b"],[["a","1"]]),([" a = 1 ; b=x=y "],[["a","1"],["b","x=y"]]),
  (["a=1;b=2;a=3"],[["a","3"],["b","2"]]),(["=v;k="],[["","v"],["k",""]]),([";;;"],[])], pilot=True)
task("reverse_words", "T",
 "Write a function `reverse_words` that returns the words of a text in reverse order, joined by single spaces. Words are separated by one or more spaces; the result has no space at either end.",
 "takes a text containing only letters and spaces; returns a text.",
 [(["hello world"],"world hello"),([""],""),(["  a   b "],"b a"),(["one"],"one")])
task("truncate", "T",
 "Write a function `truncate` that shortens a text for display. If the text has at most n characters it is returned unchanged; otherwise the result is its first n characters followed by three full stops. A character here is a Unicode code point, so an accented letter or an ideograph counts as one.",
 "takes a text and n, a natural number; returns a text.",
 [(["hello",10],"hello"),(["hello",5],"hello"),(["hello",2],"he..."),(["ñandú",3],"ñan..."),(["日本語",2],"日本..."),(["",0],""),(["a",0],"..."),(["ñandú",5],"ñandú")], pilot=True)
task("common_prefix", "T",
 "Write a function `common_prefix` that returns the longest text with which every text of a list begins, compared code point by code point. For an empty list the result is the empty text.",
 "takes a list of texts; returns a text.",
 [([[]],""),([["abc"]],"abc"),([["abc","abd","ab"]],"ab"),([["x","y"]],""),([["ñu","ñandú"]],"ñ"),([["","a"]],"")])

task("wrap_index", "A",
 "Write a function `wrap_index` that maps any integer position onto a ring of n slots: the result is the number between 0 and n-1 that differs from i by a multiple of n.",
 "takes i, a 64-bit signed integer, and n, a natural number from 1 to 1,000,000,000; returns a natural number.",
 [([5,3],2),([-1,3],2),([-3,3],0),([0,1],0),([MIN,1000000000],145224192),([MAX,7],0)])
task("midpoint", "A",
 "Write a function `midpoint` that returns the average of two integers rounded down (towards negative infinity). It must give the exact answer for every pair of 64-bit signed integers; the answer always fits in 64 bits.",
 "takes two 64-bit signed integers; returns a 64-bit signed integer.",
 [([1,2],1),([-1,-2],-2),([MAX,MAX],MAX),([MIN,MIN],MIN),([MIN,MAX],-1),([MAX,MAX-2],MAX-1),([-3,0],-2),([0,0],0),([MAX,1],2**62),([MIN,-1],-2**62-1)], pilot=True)
task("checked_sum", "A",
 "Write a function `checked_sum` that adds up a list of integers. If the exact total lies within the range of a 64-bit signed integer it returns the total, even when the sum of some of the first elements lies outside that range; otherwise it reports overflow. The list has at most 1,000 elements.",
 "takes a list of 64-bit signed integers; returns either a 64-bit signed integer or overflow (encoded in the vectors as {\"ok\": n} or \"overflow\").",
 [([[]],{"ok":0}),([[1,2,3]],{"ok":6}),([[MAX,1]],"overflow"),([[MAX,1,-1]],{"ok":MAX}),([[MIN,-1]],"overflow"),([[MAX,MAX,MIN,MIN]],{"ok":-2}),([[MIN]],{"ok":MIN})], pilot=True)
task("mod_pow", "A",
 "Write a function `mod_pow` that returns base raised to the power exp, reduced modulo m. Any number to the power 0 is 1 before reduction, so the result is 0 when m is 1.",
 "takes base, a natural number below 2^32; exp, a natural number below 2^63; and m, a natural number from 1 to 2^32; returns a natural number below m.",
 [([2,10,1000],24),([0,0,5],1),([5,0,1],0),([4294967295,2,4294967296],1),([3,MAX,7],3),([2,62,4294967296],0),([7,1,1],0)])
task("isqrt", "A",
 "Write a function `isqrt` that returns the integer square root of n: the largest natural number r such that r times r is not above n. The answer must be exact for every n in range.",
 "takes n, a natural number below 2^63; returns a natural number.",
 [([0],0),([1],1),([3],1),([4],2),([15],3),([16],4),([MAX],3037000499),([2**62-1],2147483647),([9223372030926249000],3037000498),([9223372030926249001],3037000499)], pilot=True)
task("format_cents", "A",
 "Write a function `format_cents` that writes an amount of cents as a decimal number of units with exactly two digits after the point: a minus sign first when the amount is negative, then the units with no separators and at least one digit, a full stop, and two digits. It must work for every 64-bit signed integer.",
 "takes a 64-bit signed integer; returns a text.",
 [([0],"0.00"),([5],"0.05"),([-5],"-0.05"),([1205],"12.05"),([-1205],"-12.05"),([123456789],"1234567.89"),([-100],"-1.00"),
  ([MIN],"-92233720368547758.08"),([MAX],"92233720368547758.07"),([-99],"-0.99")], pilot=True)
task("floor_div_mod", "A",
 "Write a function `floor_div_mod` that divides a by b and returns the quotient rounded towards negative infinity together with the remainder that goes with it, so that a equals quotient times b plus remainder and the remainder is zero or has the sign of b. b is never 0, and the pair (smallest 64-bit integer, -1) is never given.",
 "takes two 64-bit signed integers; returns a pair of 64-bit signed integers (quotient, remainder).",
 [([7,2],[3,1]),([-7,2],[-4,1]),([7,-2],[-4,-1]),([-7,-2],[3,-1]),([0,5],[0,0]),([-6,3],[-2,0]),([MIN,1],[MIN,0]),([MIN,2],[-2**62,0]),([-1,MAX],[-1,MAX-1])])
task("hms", "A",
 "Write a function `hms` that writes a duration in seconds as hours, minutes and seconds separated by colons: hours with as many digits as needed and no padding, minutes and seconds with exactly two digits.",
 "takes a natural number below 2^63; returns a text.",
 [([0],"0:00:00"),([59],"0:00:59"),([60],"0:01:00"),([3599],"0:59:59"),([3600],"1:00:00"),([86399],"23:59:59"),([360000],"100:00:00"),([MAX],"2562047788015215:30:07")])

if __name__ == "__main__":
    json.dump(P, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
    print(len(P), "prompts;", sum(p["pilot"] for p in P), "in pilot;", sum(len(p["cases"]) for p in P), "cases")
