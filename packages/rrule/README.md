# hirsel.ai/rrule

Expand one all-day [RFC 5545 recurrence rule](https://www.rfc-editor.org/rfc/rfc5545#section-3.3.10)
into a sorted list of distinct `std.time.Date` values. The package uses only the standard library.

With the package imported as `rrule`, this call visits five calendar months
and returns January 31, March 31 and May 31.

```hirsel
let start = option.unwrap(std.time.date(2024, 1, 31))
let dates = rrule.expand(start, "FREQ=MONTHLY;COUNT=3", [], [], 5)
```

The arguments are DTSTART, the RRULE value, RDATEs, EXDATEs and a period budget.
Supply bare rule text without the `RRULE:` property prefix. Names and tokens
are ASCII case-insensitive. Parts may occur in any order, once each.
The result is `Result[List[std.time.Date], rrule.Error]`.

## Supported DATE rules

| Part | Values |
| --- | --- |
| FREQ | DAILY, WEEKLY, MONTHLY or YEARLY |
| COUNT or UNTIL | Exactly one. A positive count or an inclusive Gregorian date in YYYYMMDD form |
| INTERVAL | Positive step in frequency periods, default 1. Both COUNT and INTERVAL are limited to 2147483647 |
| WKST | MO through SU, default MO |
| BYMONTH | Months 1 through 12 |
| BYMONTHDAY | Days 1 through 31 or −1 through −31 from the end. Invalid with WEEKLY |
| BYDAY | Weekdays MO through SU. MONTHLY and YEARLY also accept signed ordinals from 1 through 53 in magnitude |
| BYSETPOS | Signed positions from 1 through 366 in magnitude. Requires another BY part |

BY parts accept comma-separated lists. A negative position counts from the end.
For instance, `FREQ=MONTHLY;BYDAY=MO,TU,WE,TH,FR;BYSETPOS=-1;COUNT=6`
selects the last weekday in each of six months. Numeric BYDAY counts within
a month, except for YEARLY without BYMONTH, where it counts within the year.

Each selected period starts on its calendar boundary. The generator filters
its dates, applies BYSETPOS in calendar order, then clips to DTSTART and
UNTIL. Invalid dates never consume COUNT. A monthly rule without day filters
uses the original day of the month, so skipping February preserves March 31.
Use a DTSTART that matches the rule. Where RFC 5545 leaves a mismatched start
undefined, this package uses it as the interval anchor and lower bound and
emits it only if selected.

RDATE adds dates even outside those bounds. EXDATE takes precedence over
both sources, including DTSTART. Removing a date never refills COUNT.

## Bounds and errors

A period is one visited day, week, month or year. A period with no matches
still costs one. INTERVAL skips intervening periods at no cost. The calendar
is limited to the representable dates in years 0000 through 9999.
Expansion materializes the complete result and buffers at most one period
of candidates (366 dates). Choose the budget and explicit date lists to fit
the caller's memory allowance.

- `Invalid` covers malformed dates, numbers, duplicate parts and illegal combinations.
- `Unsupported` covers unbounded series, other frequencies and unknown parts,
  including BYWEEKNO, BYYEARDAY and time-of-day filters. This API has no
  DATE-TIME, time zone or iCalendar file parser.
- `Exhausted` means the next period would exceed the budget. A COUNT for
  February 30 can never succeed. An UNTIL can end the same search with an empty list.
- `OutOfRange` means the calendar ended before COUNT was reached.

An error returns no partial list. The [examples](laws/examples.hirsel) use
the date portions of [RFC 5545 section 3.8.5.3](https://www.rfc-editor.org/rfc/rfc5545#section-3.8.5.3).
The [calendar check](laws/oracle.hirsel) walks 400 Gregorian years day by day.
