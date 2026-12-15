## sieve_count
Write a function `sieve_count` that returns how many prime numbers are strictly below n.
Signature: takes n, a natural number not above 1,000,000; returns a natural number.

## rotate_left
Write a function `rotate_left` that returns the list rotated to the left by k places: the element at position k (counting from 0) becomes the first. k may be larger than the length; rotating an empty list gives an empty list.
Signature: takes a list of 64-bit signed integers and a natural number k below 2^63; returns a list of the same integers.

## apply_swaps
Write a function `apply_swaps` that applies a sequence of swaps to a list and returns the list that results. Each swap is a pair of positions counted from 0; the elements at the two positions change places. Swaps are applied in order. A swap in which either position is outside the list is skipped.
Signature: takes a list of 64-bit signed integers and a list of pairs of natural numbers; returns a list of integers.

## histogram
Write a function `histogram` that counts how often each of the values 0 to 9 occurs in a list. The result has exactly ten entries: entry i is the number of elements equal to i. Elements outside 0 to 9 are ignored.
Signature: takes a list of 64-bit signed integers; returns a list of ten natural numbers.

## ledger
Write a function `ledger` that applies transfers to accounts and returns the accounts afterwards, in their original order. A transfer moves an amount of cents from one named account to another. Transfers are applied in order. A transfer is skipped, changing nothing, when either name is not an account, when both names are the same, or when the source account holds less than the amount. A transfer of 0 cents is allowed. Account names are unique. Balances stay below 2^62.
Signature: takes a list of accounts (each has name, a text, and cents, a natural number) and a list of transfers (each has from, a text; to, a text; cents, a natural number); returns a list of accounts.

## life_step
Write a function `life_step` that computes the next generation of Conway's Game of Life on a finite rectangular grid. Cells outside the grid are dead. A live cell with two or three live neighbours (of its eight) stays alive; a dead cell with exactly three live neighbours becomes alive; every other cell is dead. The grid may have no rows.
Signature: takes a list of rows, each a list of booleans, all rows of the same length; returns a grid of the same shape.

## running_max
Write a function `running_max` that returns a list of the same length in which each element is the largest of the input elements up to and including that position.
Signature: takes a list of 64-bit signed integers; returns a list of 64-bit signed integers.

## rpn
Write a function `rpn` that evaluates an expression in reverse Polish notation. Each token is either a decimal integer, optionally with a leading minus sign, or one of the operators +, - and *. An integer is pushed; an operator takes the two most recent values (the earlier one is the left operand) and pushes the result. The answer is the single value left at the end. The evaluation is an error when an operator finds fewer than two values, when a token is neither an integer nor an operator, or when the number of values left at the end is not exactly one. Every intermediate value fits in 64 bits.
Signature: takes a list of texts; returns either a 64-bit signed integer or an error (encoded in the vectors as {"ok": n} or "error").

## word_count
Write a function `word_count` that counts the words of a text. A word is a maximal run of characters other than space, tab and newline.
Signature: takes a text; returns a natural number.

## is_palindrome
Write a function `is_palindrome` that says whether a text reads the same in both directions when only its letters and digits are considered and upper and lower case are treated as equal. The text contains only ASCII characters. A text with no letters or digits is a palindrome.
Signature: takes a text; returns a boolean.

## caesar
Write a function `caesar` that shifts every ASCII letter of a text k places forward in the alphabet, wrapping around from z to a, and keeping upper and lower case. A negative k shifts backwards. Every other character is left as it is.
Signature: takes a text and k, an integer between -1,000,000,000 and 1,000,000,000; returns a text.

## rle
Write a function `rle` that encodes a text by runs: each maximal run of the same letter becomes that letter followed by the length of the run in decimal. Upper and lower case are different letters. The empty text encodes to the empty text.
Signature: takes a text made of ASCII letters only; returns a text.

## parse_pairs
Write a function `parse_pairs` that reads settings from a text. Entries are separated by semicolons. An entry is a key, an equals sign and a value; the key ends at the first equals sign, so a value may contain further equals signs. Spaces around the key and around the value are removed. An entry with no equals sign is ignored, and so is an empty entry. The key or the value may be empty. When a key occurs again, the later value replaces the earlier one and the key keeps the position of its first occurrence.
Signature: takes a text; returns a list of pairs of texts (key, value), in order of first occurrence of each key.

## reverse_words
Write a function `reverse_words` that returns the words of a text in reverse order, joined by single spaces. Words are separated by one or more spaces; the result has no space at either end.
Signature: takes a text containing only letters and spaces; returns a text.

## truncate
Write a function `truncate` that shortens a text for display. If the text has at most n characters it is returned unchanged; otherwise the result is its first n characters followed by three full stops. A character here is a Unicode code point, so an accented letter or an ideograph counts as one.
Signature: takes a text and n, a natural number; returns a text.

## common_prefix
Write a function `common_prefix` that returns the longest text with which every text of a list begins, compared code point by code point. For an empty list the result is the empty text.
Signature: takes a list of texts; returns a text.

## wrap_index
Write a function `wrap_index` that maps any integer position onto a ring of n slots: the result is the number between 0 and n-1 that differs from i by a multiple of n.
Signature: takes i, a 64-bit signed integer, and n, a natural number from 1 to 1,000,000,000; returns a natural number.

## midpoint
Write a function `midpoint` that returns the average of two integers rounded down (towards negative infinity). It must give the exact answer for every pair of 64-bit signed integers; the answer always fits in 64 bits.
Signature: takes two 64-bit signed integers; returns a 64-bit signed integer.

## checked_sum
Write a function `checked_sum` that adds up a list of integers. If the exact total lies within the range of a 64-bit signed integer it returns the total, even when the sum of some of the first elements lies outside that range; otherwise it reports overflow. The list has at most 1,000 elements.
Signature: takes a list of 64-bit signed integers; returns either a 64-bit signed integer or overflow (encoded in the vectors as {"ok": n} or "overflow").

## mod_pow
Write a function `mod_pow` that returns base raised to the power exp, reduced modulo m. Any number to the power 0 is 1 before reduction, so the result is 0 when m is 1.
Signature: takes base, a natural number below 2^32; exp, a natural number below 2^63; and m, a natural number from 1 to 2^32; returns a natural number below m.

## isqrt
Write a function `isqrt` that returns the integer square root of n: the largest natural number r such that r times r is not above n. The answer must be exact for every n in range.
Signature: takes n, a natural number below 2^63; returns a natural number.

## format_cents
Write a function `format_cents` that writes an amount of cents as a decimal number of units with exactly two digits after the point: a minus sign first when the amount is negative, then the units with no separators and at least one digit, a full stop, and two digits. It must work for every 64-bit signed integer.
Signature: takes a 64-bit signed integer; returns a text.

## floor_div_mod
Write a function `floor_div_mod` that divides a by b and returns the quotient rounded towards negative infinity together with the remainder that goes with it, so that a equals quotient times b plus remainder and the remainder is zero or has the sign of b. b is never 0, and the pair (smallest 64-bit integer, -1) is never given.
Signature: takes two 64-bit signed integers; returns a pair of 64-bit signed integers (quotient, remainder).

## hms
Write a function `hms` that writes a duration in seconds as hours, minutes and seconds separated by colons: hours with as many digits as needed and no padding, minutes and seconds with exactly two digits.
Signature: takes a natural number below 2^63; returns a text.

