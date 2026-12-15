# The language: meaning only, no syntax

You are writing in a new, statically typed programming language that is designed to be written by AI models like you. Nobody will show you its syntax: write it the way you think such a language should look, so that a model writes it correctly at the first attempt with as few tokens as possible. Its meaning is fixed:

- Programs are sets of named top-level definitions: functions, types (records and sum types with named variants), and laws (boolean properties of functions that the compiler tests). No imports, no files, no declaration order.
- Values, not references: assigning or passing a list, map or record copies it (logically). Mutation exists only on local variables that are declared as variables, and on a parameter explicitly marked as updated in place (the caller sees the change).
- Parameter types are written; return types of named functions are written; local types are inferred.
- No null: an optional value is Some(x) or None. No exceptions: a function can fail with a typed error value; the failures and other effects (I/O, time) a function can have are inferred by the compiler; a caller either propagates a failure (the default) or handles it in an explicit catch expression.
- Integers are checked 64-bit (overflow is an error). Ints, floats, strings, bools, lists, maps (insertion ordered), sets, tuples, records, sum types, functions/lambdas.
- Pattern matching over sum types, tuples and options must be exhaustive.
- A large standard library of ordinary functions exists (map, filter, sort, group, sum, split, etc.); use the names and forms you would expect.
- Stateful objects (a cache, a ledger) are records plus functions that take the record and return or update it; there are no classes or methods with hidden state.
