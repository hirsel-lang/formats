# hirsel.ai/json_value

An owned, sendable JSON tree with zero host authority. `JsonValue` has
`Null`, `Bool`, `Number`, `String`, `Array` and `Object` variants.
Arrays own a list of values and objects own a map from strings to values.

`parse` reads one complete JSON text. Object names are compared after decoding
escapes. When a name repeats in the same object, its last value wins.
Arrays and objects both count toward the 128-container nesting limit. Syntax
and nonfinite number errors carry byte offsets. `parse_bounded` also accepts
an allocation budget in bytes. Both parse entry points report allocation
refusals as `Resources` with the refused charge.

`from_i64`, `from_u64`, `from_f64` and `from_number_str` construct
numbers. A parsed or supplied number token retains its spelling, including
the sign of zero, letter case in an exponent and trailing fractional zeros.
The parser and raw constructor share the standard JSON number grammar and
refuse tokens that round to infinity as binary64. `from_f64` maps
NaN and infinities to `Null`. `as_number_str` borrows the token, integer getters accept
integer tokens in range, and `as_f64` rounds to the nearest binary64 value.

`stringify` emits compact JSON and `stringify_pretty` indents by two spaces.
Both sort each object's decoded keys by their UTF-8 bytes and escape
strings and keys as JSON. Array order and number spellings survive rendering.

Use Hirsel's `clone(value)` to copy a tree. `equal` compares objects by their
members regardless of insertion order, arrays by element order and numeric
values by their exact spelling. Use `as_*` to borrow subtrees and `obj_get_*`
and `obj_set_*` to access object members.

## Laws

`json_test_suite` checks every [JSONTestSuite](fixtures/json_test_suite/README.md) input. From
the repository root:

```sh
hirsel test packages/json_value --all --grant Fs --fixture suite=packages/json_value/fixtures/json_test_suite
```
