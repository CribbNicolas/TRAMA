# Habit probes: a seed for the census

Fifty-eight small programs, each using one form that another language makes habitual (`let`, a ternary, a method chain, `${name}`, a line that starts with `-`). They were written to look for failures, in two independent sets (`a-` and `b-`) and four found later in review and in research (`c-`), so the share that fails says nothing about how often a model writes them. The census of stage 0.5 ([docs/eval](../../../eval/README.md)) measures that.

They are written in the syntax the creator decided ([T-012](../../../tasks/T-012-the-decided-syntax.md)): a return type and `let` were added to each probe wherever they are not the form it tests, so that each verdict is about its form. `a-01` and `b-14`, which test a binding and a return type, keep their text.

What they show today, with `python3 tools/run_probes.py`:

- 28 of 58 are rejected, and most messages do not name the TRAMA form. The three `c-` probes found in research ([round 7](../../../../research/claude/round-7.md)), `--`, a leading zero and an escape not on the list, are refused with a message that names what was meant.
- Some of the 30 that parse do not mean what their author meant. `"hello ${name}"` keeps the `$`. In `c-01`, `total // 2` is `total` followed by a comment, so a floor division written the way Python writes it halves nothing and says nothing. In `a-11`, `a-23` and `b-15` a line that starts with `-` is a separate statement whose value is discarded. `x.f(a)` in the method-chain probes now means `f(x, a)` (TRAMA-02 §2), which is what their authors meant, and `let` (`b-01`) is now TRAMA.

These are the first inputs to the table of accepted spellings and to the diagnostics for foreign forms ([ADR-0015](../../../../spec/adr/0015-a-reader-fitted-to-its-authors.md)).

## Results

| Probe | Result | Message |
|---|---|---|
| `a-01_let.probe` | rejected | a `fn` needs its return type after the parameters, found `{`: write `-> Type`, or `-> ()` when it returns nothing |
| `a-02_arrow_block_ret.probe` | parses | |
| `a-03_method_chain.probe` | parses | |
| `a-04_ternary.probe` | rejected | expected a new line or `;`, found `?` |
| `a-05_semicolons.probe` | parses | |
| `a-06_generic_angle.probe` | rejected | expected `)`, found `<` |
| `a-07_shadow.probe` | parses | |
| `a-08_match_comma.probe` | rejected | expected a new line or `;`, found `,` |
| `a-09_if_parens.probe` | parses | |
| `a-10_else_if.probe` | parses | |
| `a-11_minus_continuation.probe` | parses | |
| `a-12_pipe_arith.probe` | rejected | arithmetic after a pipeline stage needs parentheses |
| `a-13_record_braces.probe` | rejected | expected a new line or `;`, found `{` |
| `a-14_try_question.probe` | rejected | expected a new line or `;`, found `?` |
| `a-15_rust_closure.probe` | rejected | expected an expression, found `\|` |
| `a-16_dollar_interp.probe` | parses | |
| `a-17_hash_comment.probe` | rejected | expected an expression, found `#` |
| `a-18_and_or_words.probe` | rejected | expected a new line or `;`, found `and` |
| `a-19_dot_not_at_start.probe` | parses | |
| `a-20_await.probe` | rejected | expected a new line or `;`, found `github` |
| `a-21_const.probe` | rejected | expected a new line or `;`, found `limit` |
| `a-22_tuple_dot.probe` | parses | |
| `a-23_neg_line.probe` | parses | |
| `a-24_paren_line.probe` | parses | |
| `b-01_let.probe` | parses | |
| `b-02_method_chain.probe` | parses | |
| `b-03_range.probe` | rejected | expected a field name or a tuple index after `.` |
| `b-04_and_or.probe` | rejected | expected a new line or `;`, found `and` |
| `b-05_block_lambda.probe` | parses | |
| `b-06_json_string.probe` | parses | |
| `b-07_interp_call_with_string.probe` | rejected | unclosed `{` in a string; write `\{` for a literal brace |
| `b-08_named_args.probe` | parses | |
| `b-09_if_else_newline.probe` | parses | |
| `b-10_ternary.probe` | rejected | expected a new line or `;`, found `?` |
| `b-11_match_comma.probe` | rejected | expected a new line or `;`, found `,` |
| `b-12_script_with_fn.probe` | parses | |
| `b-13_typed_lambda.probe` | rejected | expected `)`, found `:` |
| `b-14_return_type_colon.probe` | rejected | a `fn` needs its return type after the parameters, found `:`: write `-> Type`, or `-> ()` when it returns nothing |
| `b-15_neg_continuation.probe` | parses | |
| `b-16_generic_fn.probe` | rejected | expected `(`, found `[` |
| `b-17_try_catch_block.probe` | parses | |
| `b-18_pipe_then_field.probe` | parses | |
| `b-19_lambda_pipe_arith.probe` | rejected | arithmetic after a pipeline stage needs parentheses |
| `b-20_some_none_eq.probe` | parses | |
| `b-21_string_concat_multiline.probe` | parses | |
| `b-22_not.probe` | parses | |
| `b-23_dot_nested.probe` | parses | |
| `b-24_unit_script.probe` | parses | |
| `b-25_elif_stmt_return.probe` | parses | |
| `b-26_arrow_fn.probe` | rejected | expected an expression, found `\|` |
| `b-27_colon_eq.probe` | rejected | expected a new line or `;`, found `:` |
| `b-28_eqeqeq.probe` | rejected | expected an expression, found `=` |
| `b-29_null_coalesce.probe` | rejected | expected a new line or `;`, found `?` |
| `b-30_semicolons.probe` | parses | |
| `c-01_floor_division.probe` | parses | |
| `c-02_double_minus.probe` | rejected | `--` is not an operator: TRAMA has no decrement, prefix or postfix, and `--` is not a comment as in SQL; write `x -= 1` or `x - 1`, or `-(-x)` for a double negation |
| `c-03_leading_zero.probe` | rejected | a number cannot start with `0` followed by a digit or `_`: `017` could mean 17, or 15 as the octal number some languages read; write `17` |
| `c-04_unlisted_escape.probe` | rejected | unknown escape `\x` in a string: the escapes are `\"` `\\` `\n` `\t` `\r` `\{` `\}` `\u{XXXX}`; for this character write `\u{41}` |

58 probes, 28 rejected, 30 parse
