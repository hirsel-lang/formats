# JSONTestSuite

`test_parsing/` holds all 318 inputs of Nicolas Seriot's
[JSONTestSuite, test_parsing/](https://github.com/nst/JSONTestSuite/tree/1ef36fa01286573e846ac449e8683f8833c5b26a/test_parsing),
unchanged, at `1ef36fa01286573e846ac449e8683f8833c5b26a` (MIT, `LICENSE`).

`expected.tsv` has one row per input: the name without `.json`, the outcome, and for `ok` the
exact text `stringify` writes. CPython's `json` module produced those texts with number
spellings kept, duplicate names resolved to the last and names sorted by UTF-8 bytes.

| Outcome | Inputs | Meaning |
| --- | ---: | --- |
| `ok` | 100 | All 95 `y_` inputs, and five `i_` numbers that underflow or exceed 64-bit integers |
| `syntax` | 185 | 174 `n_` inputs, ten `i_` inputs with unpaired surrogate escapes, and a leading BOM |
| `utf8` | 25 | Bytes that are not UTF-8, 13 of them `i_` inputs |
| `range` | 5 | `i_` numbers that round to infinity |
| `depth` | 3 | More than 128 open containers: `i_structure_500_nested_arrays`, `n_structure_100000_opening_arrays` and `n_structure_open_array_object` |

`jsonl` reads the same directory. An input with an LF before its last byte
(`n_array_newlines_unclosed`, `n_array_unclosed_with_new_lines`, `n_string_unescaped_newline`,
`y_array_with_1_and_newline`, `y_object_with_newlines`) is not one record there and is refused
on line 1. `n_structure_no_data` is an empty stream.
