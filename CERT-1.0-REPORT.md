# listunsub 1.0.0 certification report

Reviewed revision: `e9b71cff14204bb82f137f79f8fd695323a92166`. Neither release archive contains this report.

## Final scorecard

| Item | Result | Evidence |
| --- | --- | --- |
| 1 | PASS | Public API compared with 0.2.0. All 24 exports and 23 callable signatures match. The changelog records consistent body line breaks, bounded diagnostics and CLI I/O status 2. |
| 2 | PASS | All 24 declared public exports resolve from the installed top-level package. |
| 3 | PASS | Executed all 23 callable doctests, five README blocks and two guide blocks. |
| 4 | PASS | Strict mypy on source and tests passed in 39 files; both archives contain `py.typed`. |
| 5 | PASS | Contract tests check typed, bounded diagnostics without copying header values. Unavailable input and output produce a fixed diagnostic or a nonzero status, not a traceback. |
| 6 | PASS | Contracts cover the parser, formatter, header inspection, action selection and CLI outcomes. New tests assert identical CRLF output for the body argument and fields regardless of case, and continued rejection of duplicate fields. |
| 7 | PASS | Verified six primary RFC text pins, 120 fictional headers and 240 in-memory cases. RFC 6068 section 5 body normalization and duplicate-field checks were independently replayed. |
| 8 | PASS | The exact wheel was installed in a fresh Windows 3.14.6 environment and in a separate environment upgrading the original public PyPI 0.2.0. Both CLI entry points, external imports and dependency checks passed. |
| 9 | PASS | Seeded synthetic cases, closed stream readers, unavailable descriptors and a full output device were checked without network or mail transactions. |
| 10 | PASS | Eight native Windows interpreters and Ubuntu 3.14.4 verified; the platform-specific skips and the scope of the matrix are listed below. |
| 11 | PASS | Both archives passed strict Twine. README links and published examples were checked. |
| 12 | PASS | Dated 1.0.0 changelog describes compatibility, bounded diagnostics and CLI exit status. |
| 13 | PASS | Stable classifier, Python 3.10 through 3.14, MIT, project URLs, and no runtime dependencies. |
| 14 | PASS | Independently inspected all 22 wheel entries and 24 sdist members, including RECORD, license, typing marker and console entry point. |
| 15 | PASS | Ruff format (45 files) and lint, strict mypy on source and tests, and pytest with the RFC fixtures and installed-wheel test enabled. |
| 16 | PASS | A fresh reviewer confirmed the exact artifacts, original counterexamples now passing, the compatibility checks, both mutation rounds, and the five final verdicts. |
| 17 | Ready | Release branch derives from main. The merge and official registry check are recorded separately. |
| 18 | PASS | All 13 author mutations and 21 independently chosen mutations detected. |
| 19 | PASS | All five reviewers converged on the final candidate. |

## Interpreter results

| CPython | Passed | Skipped |
| --- | ---: | ---: |
| Windows 3.10.19 | 345 | 4 |
| Windows 3.11.9 | 345 | 4 |
| Windows 3.11.11 (Blender) | 345 | 4 |
| Windows 3.12.12 | 345 | 4 |
| Windows 3.13.2 | 345 | 4 |
| Windows 3.13.17 | 345 | 4 |
| Windows 3.14.2 | 345 | 4 |
| Windows 3.14.2t (GIL disabled) | 345 | 4 |
| Ubuntu 3.14.4 (WSL) | 346 | 1 |

The regular Windows rows skip the optional installation test and three tests that require a POSIX full output device. All three ran on Ubuntu. Windows 3.13.17 with the installed-wheel test enabled passed 346 tests with three POSIX skips. The exact frozen wheel also passed a separate offline Ubuntu installation and import check.

## Distribution and upgrade

The baseline 0.2.0 wheel from PyPI had SHA-256 `30091d5eefa943680cd7de9ddd6738c92fadc4716a69d767bde265d19c9e1927`. The audited 1.0.0 wheel had SHA-256 `b28988cb835326b352d511972220009c0babe998f978f288625e4d6dfc1424ec`; the audited sdist had SHA-256 `6af04b4d4677a57414ae363d3d46128362ebed85f075cd7c72d42520f09cafc8`.

## Independent reviews

- A, Public API and docs: exact wheel comparison with PyPI 0.2.0, public examples, and the documented line-break change.
- B, References: RFC 2369, 8058, 6068, 5322, 2047 and 6376 checked against fictional inputs. DKIM header inspection does not verify signatures.
- C, CLI and portability: six closed-reader cases each on Windows and Ubuntu, six full-device and eight unavailable-descriptor cases on Ubuntu. Twelve ordinary body line-break cases also passed on both systems.
- D, Distribution: every release archive member inspected. Fresh installation and the upgrade from the official 0.2.0 wheel verified.
- E, Mutation: 21 isolated changes failed existing assertions, including three distinct line-break normalization changes. Every file was restored and the nominal checks passed before and after.

## Mutation evidence

| Isolated change | First failing check |
| --- | --- |
| Omit the mailto links | `test_the_link_filters` |
| Filter out HTTPS links | `test_the_link_filters` |
| Return HTTP from the HTTPS accessor | `test_scheme_filters_are_case_insensitive` |
| Drop the mailto accessor results | `test_scheme_filters_are_case_insensitive` |
| Discard parsed comments | `test_comments_are_skipped_and_kept` |
| Suppress the ignored flag on non-list input | `test_a_field_not_starting_with_a_bracket_is_ignored` |
| Select the last preferred action instead of the first | `test_one_click_comes_first_when_everything_allows_it` |
| Read body when accessing subject | `test_fields_are_decoded_and_names_lower_cased` |
| Read subject when accessing body | `test_fields_are_decoded_and_names_lower_cased` |
| Reverse parsed signed header names | `test_signed_headers_are_lower_cased_and_unfolded` |
| Change the default wrap width to one | `test_a_long_word_stays_whole_on_the_first_line` |
| Discard the diagnostic offset | `test_the_error_is_a_value_error_with_reason_and_offset` |
| Skip body line-break normalization for plain ASCII text | `test_body_argument_and_fields_encode_line_breaks_uniformly` |

The independent round also failed `test_body_argument_and_fields_encode_line_breaks_uniformly` when normalization was restricted to the keyword argument, restricted to lower-case field names, or applied twice to an existing CRLF.