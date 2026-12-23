# Third-party notices

The Hirsel source in this repository is covered by the [MIT license](LICENSE).

| Fixture | Upstream | Pin | Notice |
| --- | --- | --- | --- |
| `packages/cbor/fixtures/rfc8949/appendix_a.json` | [`cbor/test-vectors`](https://github.com/cbor/test-vectors) | `aba89b653e484bc8573c22f3ff35641d79dfd8c1` | Machine-readable RFC CBOR examples collected by the CBOR project. The pinned upstream commit carries no separate license file; see `packages/cbor/fixtures/rfc8949/UPSTREAM-README.md`. |

The CBOR well-formedness laws restate rows of `decode_test.go` from
[fxamacker/cbor](https://github.com/fxamacker/cbor) at
`6cb148d7b87687034ea9381ef6af3d67effd299b`. Copyright (c) 2019-present Faye
Amacker, MIT license; see `packages/cbor/fixtures/LICENSE-fxamacker-cbor`.

The generated cbor2 differential rows in `packages/cbor/fixtures/cbor2_rows.hirsel`
are generated data, not copied cbor2 source. The oracle harness used cbor2 5.6.5
under `/tmp` as required by the build brief; cbor2 itself is not vendored.

| Fixture | Upstream | Pin | Notice |
| --- | --- | --- | --- |
| `packages/csv/fixtures/csvs/`, `packages/csv/fixtures/json/` and the generated `packages/csv/fixtures/spectrum_rows.hirsel` | [`maxogden/csv-spectrum`](https://github.com/maxogden/csv-spectrum) 2.0.0 | `d30e80f8b99d2eecb3778f1d7b9ed1cb425502ec` | BSD-2-Clause, see `packages/csv/fixtures/LICENSE-csv-spectrum`. |

`packages/json_value/fixtures/json_test_suite/test_parsing/` is copied from
[nst/JSONTestSuite](https://github.com/nst/JSONTestSuite) at
`1ef36fa01286573e846ac449e8683f8833c5b26a`. Copyright (c) 2016 Nicolas Seriot, MIT license;
see `packages/json_value/fixtures/json_test_suite/LICENSE`.

The `go_reader` and `go_writer` laws restate rows of Go's `encoding/csv` reader and
writer tests with this package's answers. The `python_reader` and `python_writer`
rows are CPython 3.12 `csv` output printed by `packages/csv/tools/csv_reference.py`;
CPython is not vendored. The `cpython_sniffer_cases` law adapts delimiter-detection
cases from CPython's
[`Lib/test/test_csv.py`](https://github.com/python/cpython/blob/667fcdc06b82bf6e776abe9ff3788a3216b389c4/Lib/test/test_csv.py)
at commit `667fcdc06b82bf6e776abe9ff3788a3216b389c4`
(SHA-256 `4c09a4946f0d16771c4afc5e05c548b6c58cfa52c9e177bf907edbce0bed4406`),
distributed under the Python Software Foundation License Version 2
(Copyright (c) 2001 Python Software Foundation; All Rights Reserved;
`https://docs.python.org/3/license.html`).

The code in `examples/csv.hirsel` includes portions copyright (c) 2026
Konstantin Makarchev, distributed under the [MIT license](LICENSE).

The TOML and YAML conformance fixtures carry their upstream licenses.
See the [TOML vectors](packages/toml/VECTORS.md) and [YAML vectors](packages/yaml/VECTORS.md).
The [embedded time zone data](packages/tz/README.md#updating-the-database)
comes from the public-domain IANA release.

The plist laws adapt binary, XML, keyed archive, circular array and invalid
offset fixtures from [rust-plist](https://github.com/ebarnard/rust-plist)
at `41e494e7a2e7a24eb42cc655e94eba034e1cc863`. Copyright (c) 2015 Edward
Barnard. See the [MIT license](packages/plist/LICENSE-vectors).

The dotenv laws adapt parsing and expansion test vectors from
[motdotla/dotenv](https://github.com/motdotla/dotenv) at
`4c5450405612e4368e0d46d44da01942cf22a707` (BSD-2-Clause, Copyright (c) 2015
Scott Motte) and [allan2/dotenvy](https://github.com/allan2/dotenvy) at
`cf125ddeb263c234ad83a46e5d4115b53888f24f` (MIT, Copyright (c) 2014 Santiago
Lapresta and contributors). See [packages/dotenv/LICENSE-vectors](packages/dotenv/LICENSE-vectors).

The raw block laws in `packages/snappy/laws/blocks.hirsel` adapt decoder cases from
[golang/snappy](https://github.com/golang/snappy/blob/43d5d4cd4e0e3390b0b645d5c3ef1187642403d8/snappy_test.go).
Copyright (c) 2011 The Snappy-Go Authors. All rights reserved.
See [the BSD license](packages/snappy/LICENSE-snappy-go).
