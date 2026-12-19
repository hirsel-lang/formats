# UUIDs

[Types and operations](uuid.hirsel).

`Uuid` stores 16 network-order octets. RFC 9562 version 4 uses 122 random
bits. Version 7 stores a 48-bit Unix millisecond count and 74 random bits.
Each constructor draws two words from the caller's PCG stream. Version 7
retains the low 12 bits of the first word and low 62 bits of the second.
The timestamp orders distinct milliseconds. Within one millisecond order
is random. PCG is predictable. Never use these identifiers as secrets.

Parsing accepts 32 hexadecimal digits, the 8-4-4-4-12 form or a hyphenated
UUID prefixed with `urn:uuid:`, case-insensitively. Formatting uses lowercase.
Parsing preserves every bit, including nil, max and reserved variants.
`version` reads the raw nibble. `timestamp_v7_ms` checks both version
and variant. All operations have constant bounds.

```hirsel
fn event_id(ms: u64, mut rng: std.rand.Pcg) -> Result[String, ids.uuid.Error] {
    Ok(ids.uuid.format_urn(ids.uuid.new_v7(ms, mut rng)?))
}
```

# ULIDs

[Types and operations](ulid.hirsel).

A ULID stores 48 bits of Unix milliseconds and an 80-bit suffix in network
order. `new` takes the low 16 bits of one PCG draw and all of the next.
PCG is predictable. Never use these identifiers as secrets.

`next_monotonic` draws a new suffix only on a later millisecond. Equal or
earlier times preserve the previous timestamp and increment the suffix.
An all-ones suffix returns `RandomOverflow` without advancing time or RNG.
An out-of-range timestamp returns `TimestampRange` before any draw.

`format` returns 26 uppercase Crockford Base32 digits. Byte order, comparison
and canonical string order agree. `parse` accepts either ASCII case and
rejects I, L, O and U. `parse_relaxed` also maps I and L to 1 and O to 0.
Both require a first digit of 0 through 7 to exclude 130-bit overflow.
All operations have constant bounds.

```hirsel
fn advance(text: String, ms: u64, mut rng: std.rand.Pcg) -> Result[String, ids.ulid.Error] {
    let prev = ids.ulid.parse(text)?
    Ok(ids.ulid.format(ids.ulid.next_monotonic(prev, ms, mut rng)?))
}
```
