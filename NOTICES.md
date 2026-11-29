# Third-party notices

The Hirsel source in this repository is covered by the [MIT license](LICENSE).

| Fixture | Upstream | Pin | Notice |
| --- | --- | --- | --- |
| `packages/cbor/fixtures/rfc8949/appendix_a.json` | [`cbor/test-vectors`](https://github.com/cbor/test-vectors) | `aba89b653e484bc8573c22f3ff35641d79dfd8c1` | Machine-readable RFC CBOR examples collected by the CBOR project. The pinned upstream commit carries no separate license file; see `packages/cbor/fixtures/rfc8949/UPSTREAM-README.md`. |

The generated cbor2 differential rows in `packages/cbor/fixtures/cbor2_rows.hirsel`
are generated data, not copied cbor2 source. The oracle harness used cbor2 5.6.5
under `/tmp` as required by the build brief; cbor2 itself is not vendored.
