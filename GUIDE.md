# Working with list headers

Use the standard library's email parser to split a message into fields. Pass the
List-Unsubscribe field body to listunsub, rather than passing the whole message.
The result preserves the order of the links. Parsing describes the available
actions; it does not contact the list or send a message.

```python
from listunsub import parse_header

header = parse_header("<mailto:leave@example.test>, <https://example.test/leave>")
assert header.mailto == ("mailto:leave@example.test",)
assert header.https == ("https://example.test/leave",)
```

The default parser follows RFC 2369's recovery rules. Use strict mode when a
configuration check should reject malformed input instead. Catch
`ListUnsubscribeError`, a subclass of `ValueError`; do not match its wording.

```python
from listunsub import ListUnsubscribeError, parse_header

try:
    parse_header("not a field body", strict=True)
except ListUnsubscribeError as exc:
    assert exc.reason
else:
    raise AssertionError("expected an invalid field")
```

Inspecting the field names listed in a DKIM signature is not signature
verification. Leave `dkim_verified` false unless a separate verifier has
validated a signature covering both unsubscribe fields. This package does not
authenticate the signature. An HTTPS link by itself is not a one-click instruction.
