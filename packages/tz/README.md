# tz

`tz.zone.embedded()` opens the pinned IANA database. Keep the returned
`Database` to look up multiple zones by name with `tz.zone.lookup(db, name)`.
`tz.zone.version()` reports the pin. To use other data, call
`tz.zone.parse(bytes)` or `tz.zone.load(dir, name)` with a zoneinfo directory
capability. `tz.zone.rules(text)` reads the rules a `TZ` variable spells out,
such as `CET-1CEST,M3.5.0,M10.5.0/3`. All conversion and parsing code is Hirsel. The optional loader
uses the replayable `std.file` operations and inherits the directory's path
policy.

`tz.zone.to_local(zone, utc)` returns a `std.time.Civil` and
`tz.zone.offset_at(zone, utc)` returns the offset in seconds east of UTC.
`tz.zone.local_at(zone, utc)` adds whether it is summer time and the abbreviation,
such as `CEST`.
`tz.zone.from_local(zone, civil)` returns `Unique`, `Ambiguous(early, late)`
or `Gap`. These operations preserve nanoseconds. They return `Range` if a
result falls outside the calendar supported by `std.time`. A file with
unusually many backward changes can produce more than two matches, which
returns `MultipleMatches`.

The parser uses the 64-bit block in TZif v2/v3. A POSIX footer governs the
tail of a zone, including signed or extended v3 rule times. For files with
transitions but an empty or absent footer, the tail is unspecified starting
at the last transition, as defined in RFC 9636 §3.2. The designation `-00`
also marks unspecified local time: `local_at` gives UTC with that abbreviation,
and the other conversions return `Unspecified`. DST abbreviations without rules return
`MissingRules`, since POSIX leaves those rules to the implementation.
For files with a leap table, transition times are normalized to POSIX
seconds. The leap second itself has no `std.time.Civil` representation.

The parser accepts at most 256 KiB, 16,384 transitions, 256 types, 256 leap
records, 4,096 designation bytes and 255 footer bytes. Parsing is linear in
the bounded data and grammar depth is fixed. Reverse conversion examines at
most 258 offsets, each with a binary search of the transition table or a
fixed number of footer calculations. A footer's changes are added to the table
up to the year 2100, so the calendar is worked out only for later times, and
for times before 1970 in zones without transitions of their own. Zone names are at most 255 bytes and
16 path components.

## Updating the database

The pin is IANA tzdata 2026f. The tzdata and the Kathmandu conformance
fixture derived from it are public domain under the IANA release's LICENSE.
The embedded database includes canonical names and IANA aliases from the
standard release source set. Byte-identical TZif records share one entry.
A sorted index points into independently compressed record blocks, and lookup
inflates only the block containing the selected record.

Update `VERSION` and `SHA256` in `tools/tz_data/main.hirsel` to the new release. From
the repository root, compile the release into a work directory with its own `zic`,
then pack it:

```sh
mkdir -p .tzwork && cd .tzwork
for part in data code; do curl -fL -o tz$part.tar.gz https://data.iana.org/time-zones/releases/tz${part}2026f.tar.gz; tar -xzf tz$part.tar.gz; done
make zic
./zic -b slim -d zones africa antarctica asia australasia europe northamerica southamerica etcetera factory backward
cd .. && hirsel run tools/tz_data --frozen -- --write .tzwork
```

The `zic` of an older release can write files that break RFC 9636, or miss a change
that only renames the time in force.

The tool checks the archive's SHA-256 and `version`, parses and packs the zones and
compresses them with `std.flate`. `--check .tzwork` verifies that the committed database holds
exactly that packed index. The checked-in data was packed from the output of zic 2026f.
Then review the conformance rows against the new release with
`hirsel test packages/tz --all --locked --rerun`.

[IANA tzdata 2026f](https://data.iana.org/time-zones/releases/tzdata2026f.tar.gz) · [RFC 9636](https://www.rfc-editor.org/rfc/rfc9636.html)
