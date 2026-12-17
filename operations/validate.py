"""Validate a URLNI descriptor offline with the Python standard library."""

import argparse
import ipaddress
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit


SCHEMA = json.loads(
    (Path(__file__).resolve().parents[1] / "models/address.schema.json").read_text(encoding="utf-8")
)
FIELDS = ("scope", "url", "urn", "uri")
SECRET_PREFIXES = ("pa_at_", "pa_sess_", "lk_svc_", "lk_sess_", "lk_exec_", "tmrcpt1.", "sk-")
DNS_LABEL = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", re.IGNORECASE)
ERROR_CODES = {"scope": "URLNI-SCOPE", "url": "URLNI-URL", "urn": "URLNI-URN", "uri": "URLNI-URI"}


def _validate_origin(value):
    try:
        parts = urlsplit(value)
        host = parts.hostname
        if not host or parts.port == 0:
            raise ValueError
        if ":" in host or all(c in "0123456789." for c in host):
            ipaddress.ip_address(host)
        elif len(host) > 253 or not all(DNS_LABEL.fullmatch(label) for label in host.split(".")):
            raise ValueError
    except ValueError:
        raise ValueError("URLNI-URL: expected a valid HTTP(S) origin and port") from None


def validate(record):
    """Raise a value-free diagnostic on bad input. No resources are resolved."""
    if not isinstance(record, dict) or set(record) != set(SCHEMA["required"]):
        raise ValueError("URLNI-SHAPE: expected exactly schema, scope, url, urn and uri")
    if record["schema"] != SCHEMA["properties"]["schema"]["const"]:
        raise ValueError("URLNI-SHAPE: unsupported descriptor version")
    for field in FIELDS:
        value = record[field]
        rule = SCHEMA["properties"][field]
        if not isinstance(value, str) or len(value) > rule["maxLength"] or not re.fullmatch(rule["pattern"], value):
            raise ValueError(f"{ERROR_CODES[field]}: invalid {field} syntax")
        if any(segment.startswith(SECRET_PREFIXES) for segment in re.split(r"[/@:]", value)):
            raise ValueError("URLNI-SECRET: credential-looking value in descriptor")
    domain, *labels = record["scope"].removeprefix("scope://").split("/")
    if ".." in domain or domain.endswith((".", "-")) or any(label.endswith("-") for label in labels):
        raise ValueError("URLNI-SCOPE: invalid WellManifest scope segment")
    _validate_origin(record["url"])
    if any(segment in {".", ".."} for segment in record["uri"].split("/")):
        raise ValueError("URLNI-URI: dot segments are not allowed in an action identifier")


def _unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("URLNI-SHAPE: duplicate JSON member")
        result[key] = value
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("descriptor", help="Path to a JSON descriptor or - for stdin")
    args = parser.parse_args()
    limit = 64 * 1024
    try:
        if args.descriptor == "-":
            data = sys.stdin.buffer.read(limit + 1)
        else:
            with Path(args.descriptor).open("rb") as stream:
                data = stream.read(limit + 1)
        if len(data) > limit:
            raise ValueError("URLNI-SHAPE: descriptor exceeds 64 KiB")
        document = json.loads(data.decode("utf-8"), object_pairs_hook=_unique_pairs)
        validate(document)
    except (OSError, UnicodeError, RecursionError, json.JSONDecodeError):
        print("URLNI-SHAPE: could not read a UTF-8 JSON descriptor", file=sys.stderr)
        return 2
    except ValueError as exc:
        print(exc, file=sys.stderr)
        return 2
    print("URLNI address valid")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
