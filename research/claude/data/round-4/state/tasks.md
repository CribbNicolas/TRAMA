# Five tasks with state

Each task asks for one function, `run`. It receives a list of operations and returns a list of results, one per operation, in order. Every result is a text:

- an operation that produces a value gives that value: an integer in decimal (`"7"`), a list as its items in brackets separated by commas with no spaces (`"[1,2,3]"`, `"[]"`), a time or a state as the text given below;
- an operation that is not allowed in the current state, or whose argument is not valid, gives `"error"` and changes nothing;
- any other operation gives `"ok"`.

Each operation is a pair: its name (a text) and its argument. Operations that take no argument receive 0 (or `""` where the argument is a text).

Write each task in the language you are asked for, as one file, using only the standard library. The function must be named `run` and have the signature given for that language. You may write any other definitions you need in the file.

- Python: `def run(...)` with the parameters below; the operations are a list of tuples `(name, arg)`; it returns a list of `str`.
- Rust: `pub fn run(...)` with the parameters below; the operations are a `&[(String, i64)]` (task 4: `&[(String, String)]`); it returns `Vec<String>`.

---

## 1. simple_linked_list

Write a prototype of a music player. Each song is a number. Given a list of song numbers, create a singly linked list; it must be possible to reverse the list so the songs play in the opposite order.

Signature: takes `initial`, a list of 64-bit integers, pushed in order onto an empty list before the operations; and the operations. Operations:

- `push(n)`: add n at the head.
- `pop`: remove the head and give its value; `"error"` if the list is empty.
- `peek`: give the value at the head without removing it; `"error"` if empty.
- `count`: give the number of elements.
- `to_list`: give the elements from head to tail.
- `reverse`: reverse the list in place.

Example: initial `[]`; operations `push 1, push 2, pop, push 3, count, pop, pop, count` give `ok, ok, 2, ok, 2, 3, 1, 0`.

## 2. linked_list

A doubly linked list represents a train route; each station is a number. Routes can be extended or shortened at either end, and a station can be removed from anywhere in the route. The size of a route is its number of stations.

Signature: takes the operations. Operations:

- `push(n)`: add n at the end.
- `pop`: remove the last element and give its value; `"error"` if empty.
- `unshift(n)`: add n at the beginning.
- `shift`: remove the first element and give its value; `"error"` if empty.
- `delete(n)`: remove the first element equal to n, if any; it is `"ok"` whether or not one was found.
- `count`: give the number of elements.

Example: `push 31, count, unshift 43, count, shift, count, pop, count` give `ok, 1, ok, 2, 43, 1, 31, 0`.

## 3. circular_buffer

A circular buffer uses a single fixed-size buffer as if its ends were joined. It starts empty with a given capacity. Writing appends after the newest element. Reading removes and gives the oldest element. When the buffer is full, a normal write fails; a forced write (overwrite) replaces the oldest element instead. When the buffer is not full, an overwrite is a normal write.

Signature: takes `capacity`, a natural number of at least 1; and the operations. Operations:

- `write(n)`: append n; `"error"` if the buffer is full.
- `overwrite(n)`: append n, replacing the oldest element if the buffer is full.
- `read`: remove the oldest element and give it; `"error"` if empty.
- `clear`: remove every element.

Example: capacity 2; `clear, write 1, write 2, overwrite 3, overwrite 4, read, read, read` give `ok, ok, ok, ok, ok, 3, 4, error`.

## 4. stopwatch

A stopwatch keeps track of lap times. It has three states: `ready` (initial), `running` and `stopped`. Its commands:

| Command | From | To | Effect |
|---|---|---|---|
| `start` | ready | running | start tracking time |
| `start` | stopped | running | resume tracking time |
| `stop` | running | stopped | stop tracking time |
| `lap` | running | running | add the current lap to the previous laps, then reset the current lap to zero |
| `reset` | stopped | ready | reset the current lap and clear the previous laps |

A command from any other state gives `"error"`. Times are texts `HH:MM:SS` with at least two digits of hours.

Signature: takes the operations, each a pair of texts (name, argument). Operations, besides the four commands:

- `advance(t)`: time passes by t (a `HH:MM:SS` text); only a running stopwatch counts it. Always `"ok"`.
- `state`: give `ready`, `running` or `stopped`.
- `current_lap`: give the time of the current lap.
- `previous_laps`: give the previous laps, oldest first, as a list of times (`"[00:11:22,00:01:00]"`).
- `total`: give the current lap plus all previous laps.

Example: `start, advance 00:11:22, lap, previous_laps, stop, previous_laps` give `ok, ok, ok, [00:11:22], ok, [00:11:22]`.

## 5. bank_account

Implement a bank account that can be opened and closed, and that supports deposits and withdrawals. Operations on an account that is not open fail; opening an account that is already open fails. A closed account can be opened again and then starts with a balance of 0.

Signature: takes the operations. Operations:

- `open`: open the account with balance 0; `"error"` if it is open.
- `close`: close it; `"error"` if it is not open.
- `deposit(n)`: add n; `"error"` if the account is not open or n is not greater than 0.
- `withdraw(n)`: remove n; `"error"` if the account is not open, n is not greater than 0, or n is greater than the balance.
- `balance`: give the balance; `"error"` if the account is not open.

Example: `open, deposit 100, deposit 110, withdraw 200, deposit 60, withdraw 50, balance` give `ok, ok, ok, ok, ok, ok, 20`.
