# XML

`xml.reader` takes an owned byte buffer. Pull one event at a time with
`xml.next`, through the final `None`, to check the entire document. Each
event owns its values. The reader retains the source bytes and open namespace
scopes. It does not build a tree or read from a host stream. An empty element
produces both `Start` and `End`.

`xml.parse` returns a document node table with parent, child and sibling
indices. `xml.root` gives the document element index. Comments and processing
instructions can also appear at document level. Adjacent character nodes can
come from different source constructs, including CDATA sections.

`xml.write` serializes a parsed document as UTF-8 and escapes text and
attribute values. `xml.canonical` uses the XML test suite's James Clark
canonical form, with sorted attributes, no comments and explicit end tags.

The reader handles XML 1.0 Fifth Edition and Namespaces 1.0. It recognizes
UTF-8, UTF-16, declared UTF-16BE/LE, ISO-8859-1 and US-ASCII. It applies XML
1.0 processing rules to declarations with a version in the form `1.x`.
`DtdForbidden` covers every document type declaration. Entity handling is
limited to character references and the five predefined entities. The
package uses no host calls or FFI.

`xml.defaults` limits the source to one MiB, nesting to 128 elements,
attributes to 128 per element, and names to 1,024 UTF-8 bytes. The reader's
step budget counts consumed input bytes and namespace lookup and comparison
work over the lifetime of the reader. The writer uses a Hirsel step bound and
applies the byte limit to emitted bytes. Both APIs return typed limits.

## Conformance

Extract the suite under the repository (for example `.xmlconf/xmlconf`), then from the
repository root stage and run the generated laws:

```sh
hirsel run tools/xmlconf --frozen -- .xmlconf/xmlconf .xmlconf/stage
hirsel lock .xmlconf/stage
hirsel test .xmlconf/stage/xml --all --test-timeout 300
```

`tools/xmlconf` copies this package into the stage and appends four laws. CI runs them nightly
and on manual dispatch.

| Law | Cases | Each case must |
| --- | ---: | --- |
| `xmlconf_syntax_refusals` | 244 | be malformed without a DTD and return a syntax, name, character or encoding error, never `DtdForbidden` |
| `xmlconf_canonical_output` | 273 | parse, and match the archive's canonical output for the 151 cases that have one |
| `xmlconf_dtd_refusals` | 875 | be well-formed with a DTD and return exactly `DtdForbidden` |
| `xmlconf_malformed_dtd_refusals` | 773 | be malformed with a DTD and return a typed refusal |

Well-formed cases whose DTD can be removed appear in both the second and third rows.
Only the first two test the parser's grammar. The last two test the refusal of every DTD, and
`.xmlconf/stage/dtd_refused.tsv` lists their cases. `.xmlconf/stage/skipped.tsv` lists the 620
skipped cases with a reason: 310 apply to an earlier XML edition, 274 to XML or Namespaces 1.1,
27 have a discretionary outcome and 9 turn namespace processing off.

Use the [W3C XML Conformance Test Suite 20130923 archive](https://www.w3.org/XML/Test/xmlts20130923.tar.gz).
The [suite process](https://www.w3.org/XML/Test/XMLConformanceTS-Process-20031210.html#ownership)
specifies the W3C Software License for contributions. The archive also contains
older tests with their own notices, including James Clark's redistribution
terms in `xmltest/readme.html`. The law reads the archive from a scratch
directory. The checked-in contract cases are original, under this repository's
license.

`xmlconf_canonical_output` removes an internal subset that holds only element declarations and
CDATA attribute declarations without defaults, since those do not change the canonical output.
Documents that are valid or only fail validation count as well-formed.
