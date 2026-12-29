# XML

`xml.reader` takes an owned byte buffer. Pull one event at a time with
`xml.next`, through the final `None`, to check the entire document. Each
event owns its text. Names are counted `Rc[Name]` values, which events may
share, so an event cannot be sent to another task. Copy out the text to send.
The reader retains the source bytes and open namespace scopes. It does
not build a tree or read from a host stream. An empty element produces both
`Start` and `End`.

For incremental input, start with `xml.stream(limits)`. Pass each byte chunk to
`xml.feed(mut parser, chunk)` and consume the returned events in order.
Call `xml.finish(mut parser)` once at EOF and consume that batch too. An empty
feed has no effect. Any error or a successful finish seals the stream.
Keep results provisional until finish succeeds.

Chunks may split any encoding unit, reference or markup. Join adjacent
`Text` events when comparing with the pull reader. Both interfaces share
the same decoding, grammar, namespace scopes and limits. `Start` includes
expanded element and attribute names. `End` carries the element name again.
The stream discards consumed input after each feed. Allow space for the
largest chunk, unfinished token, open scopes and returned events. A single
unfinished tag, comment or CDATA section may reach the input limit.

To read without an allocation per event, use `give`, `step` and `last` on the
same stream in place of `feed` and `finish`:

```
xml.give(mut parser, chunk)?
while let Some(token) = xml.step(mut parser)? {
    match token {
        Opened => open(xml.token_name(parser), xml.attribute_count(parser)),
        Closed => close(),
        Characters => add(xml.token_text(parser)),
        xml.Commented | xml.Instructed => {},
    }
}
```

After the final chunk call `xml.last(mut parser)` and step through `None` again.
`token_name`, `token_text`, `attribute_name` and `attribute_value` view the
stream, and the next step replaces what they show. `name_id` and `attribute_id`
number the names. Equal numbers mean equal names, so a reader can keep what a
name means to it in a list. A name can get another number later.

After an Opened token, `xml.leaf(mut parser)` reads the rest of an element that
holds only text, when all of it is there. It returns true with the stream on the
Closed token and the text in `token_text`. When it returns false, go on with
`step`. The attributes are gone in both cases, so read them first.

Many files repeat one small element, such as a cell of a sheet, with attributes
and a single child that holds only text. Before a `step`, `xml.record(mut parser, name, child)`
reads the next such element at once, by the `name_id` of the element and of its
child. The parser then stands on its Closed token, with the attributes still
there and the child's text in `record_text`. False reads nothing: the element is
not all there, or not spelled like an earlier one, and `step` reads it. Both cost
the same steps and refuse the same input.

`xml.parse` returns a document whose nodes are numbered in document order.
`xml.root` gives the document element. Walk with `node_child`, `node_next` and
`node_parent`:

```
let mut at = xml.node_child(doc, xml.root(doc))
while let Some(i) = at {
    match xml.node_kind(doc, i) {
        Tag => open(xml.node_name(doc, i), xml.node_attributes(doc, i)),
        xml.Characters => add(xml.node_text(doc, i)),
        xml.Remark | xml.InstructionNode => {},
    }
    at = xml.node_next(doc, i)
}
```

`node_attribute_name` and `node_attribute_value` take an attribute's place in
the start tag. Names and text are views of the document, which keeps UTF-8
input as its text instead of copying each piece. Its input and decoded text
must stay below 4 GiB. Comments and processing instructions can also appear at
document level. Adjacent character nodes can come from different source
constructs, including CDATA sections.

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

From 2.x, replace `xml.nodes(doc)[i]` with the `node_` functions above. The pull
and stream interfaces are the same. From 1.x, use the name in `End(name)` as `name.qualified`, and wrap a `Name` in
`rc.new` when you build an `Element` or `Attribute`. Reads such as
`element.name.local` stay as they are.

## Event workload

From the repository root, run `hirsel run tools/xml_events --frozen -- stream < input.xml`.
The `stream`, `page` and `split` modes request 64 KiB, 4 KiB and 257 bytes per read.
For a shared string table, feed each mode the same UTF-8 bytes as `pull`.
Use `<sst xmlns="urn:labels">` followed by 1,024 or 32,768 elements of the form
`<si><t>item 00000000 &amp; café</t></si>`, numbered from zero in eight
decimal digits, and `</sst>`. Put no whitespace between tags.

The `pull` mode uses the whole buffer. Each accepts up to 64 MiB with a step
budget of 1,073,741,824. Compare stdout byte for byte after a successful exit.
Each process reports cold state to `hirsel-perf` on stderr. Visited bytes
count input bytes and returned bytes count the complete event transcript.

Text passes through as UTF-8. A NUL byte introduces each other event, followed
by S, E, C or P for start, end, comment or processing instruction. Every field
ends in NUL. A name has qualified spelling, prefix, local name and namespace
URI. Start holds a name, each attribute name and value in order, then an empty
field. End holds the qualified spelling, comment the body, and processing
instruction the target and data.

## Conformance

Extract the suite under the repository (for example `.xmlconf/xmlconf`), then from the
repository root stage and run the generated laws:

```sh
hirsel run tools/xmlconf --frozen -- .xmlconf/xmlconf stage
hirsel lock .xmlconf/stage
hirsel test .xmlconf/stage/xml --all --test-timeout 300
```

`tools/xmlconf` copies this package into the stage and appends four laws. CI runs them nightly
and on manual dispatch. Every row now also runs through `feed` in 17-byte
pieces and `finish` on success. For accepted documents, compare the event
transcript with the pull reader, joining adjacent text. For refusals, check
the same allowed error categories independently on both paths. The canonical
comparison uses the whole document. No DTD is loaded.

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
