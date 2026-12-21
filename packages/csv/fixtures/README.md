# CSV fixtures

- `csvs/` and `json/` contain the paired input and expected records from
  [csv-spectrum 2.0.0](https://github.com/maxogden/csv-spectrum/tree/d30e80f8b99d2eecb3778f1d7b9ed1cb425502ec),
  commit `d30e80f8b99d2eecb3778f1d7b9ed1cb425502ec`. Max Ogden's
  [package.json](https://github.com/maxogden/csv-spectrum/blob/d30e80f8b99d2eecb3778f1d7b9ed1cb425502ec/package.json#L14)
  declares BSD-2-Clause. The first record is the header from the JSON keys.

`location_coordinates.csv` contains a bare quote in an unquoted field.
Hirsel checks the documented refusal at that quote. The upstream JSON
fixture also differs from the CSV input's phone number.

`spectrum_rows.hirsel` is generated: from the repository root run
`hirsel run tools/csv_spectrum --frozen`, then
`hirsel fmt packages/csv/fixtures/spectrum_rows.hirsel`. The CPython rows pasted into
`laws/csv_laws.hirsel` come from `python3 -I tools/csv_reference.py`.
