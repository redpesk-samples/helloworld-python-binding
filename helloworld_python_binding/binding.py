#!/usr/bin/python3
"""AFB helloworld service implemented with afb-libpython."""

from __future__ import annotations

import argparse
import json
import os
from typing import Any, Optional

import libafb

API_NAME = "helloworld"
VERSION = "2.0.0"
SUM_ERROR = "parameter should be a JSON array of integers"
HELLO_REPLY_MAX_BYTES = 99
I64_MIN = -(2**63)
I64_MAX = 2**63 - 1

_verb_called_event = None


def _json_compact(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def _afb_string(value: Any) -> str:
    """Approximate AFB's predefined STRINGZ conversion used by the C sample."""
    if value is None or value == "null":
        return "world"

    if isinstance(value, str):
        return value

    if isinstance(value, bool):
        return "true" if value else "false"

    if isinstance(value, int):
        if not I64_MIN <= value <= I64_MAX:
            raise OverflowError("Python int too large to convert to AFB signed 64-bit integer")
        return str(value)

    if isinstance(value, float):
        # The AFB numeric-to-string conversion used by the reference test pads
        # floating-point values to an 18-character field (e.g. 3.14).
        return f"{value:18g}"

    if isinstance(value, (dict, list)):
        return _json_compact(value)

    return str(value)


def _truncate_utf8(value: str, max_bytes: int = HELLO_REPLY_MAX_BYTES) -> str:
    encoded = value.encode("utf-8")
    if len(encoded) <= max_bytes:
        return value

    encoded = encoded[:max_bytes]
    while encoded:
        try:
            return encoded.decode("utf-8")
        except UnicodeDecodeError as exc:
            encoded = encoded[: exc.start]
    return ""


def make_hello_reply(args: tuple[Any, ...]) -> str:
    who = "world" if not args else _afb_string(args[0])
    return _truncate_utf8(f"Hello {who}!")


def sum_values(args: tuple[Any, ...]) -> int:
    if len(args) != 1 or not isinstance(args[0], list):
        raise ValueError(SUM_ERROR)

    total = 0
    for item in args[0]:
        # json-c distinguishes booleans from integers; Python bool subclasses int.
        if isinstance(item, bool) or not isinstance(item, int):
            raise ValueError(SUM_ERROR)
        if not I64_MIN <= item <= I64_MAX:
            raise ValueError(SUM_ERROR)
        # Match the C binding's signed int64 accumulator and the Rust
        # implementation's explicit wrapping_add().
        total = ((total + item + 2**63) % 2**64) - 2**63

    return total


def _publish_verb_called(request: Any, verb: str) -> None:
    if _verb_called_event is None:
        raise RuntimeError("verb_called event is not initialized")

    # afb-libpython does not expose the afb_req_context() helper used by the C
    # sample. Ensuring the subscription before every push preserves the same
    # externally visible per-session behaviour; AFB subscription is idempotent.
    libafb.evtsubscribe(request, _verb_called_event)
    libafb.evtpush(_verb_called_event, verb)


def hello_cb(request: Any, *args: Any):
    _publish_verb_called(request, "hello")
    return (0, make_hello_reply(args))


def sum_cb(request: Any, *args: Any):
    _publish_verb_called(request, "sum")
    try:
        total = sum_values(args)
    except ValueError:
        libafb.error(request, SUM_ERROR)
        return (-1, SUM_ERROR)
    return (0, total)


def api_control_cb(api: Any, state: str) -> int:
    global _verb_called_event

    if state == "ready":
        _verb_called_event = libafb.evtnew(api, "verb_called")
        if _verb_called_event is None:
            libafb.error(api, "failed to create verb_called event")
            return -1
        libafb.notice(api, "event %s/verb_called created", API_NAME)

    return 0


HELLOWORLD_VERBS = [
    {
        "uid": "hello",
        "verb": "hello",
        "callback": hello_cb,
        "info": "Echoes the input argument",
        "sample": ["Bob", 42],
    },
    {
        "uid": "sum",
        "verb": "sum",
        "callback": sum_cb,
        "info": "Sums a JSON array of integers",
        "sample": [[1, 2, 3, 10]],
    },
]


def create_api(uri: Optional[str] = None) -> Any:
    api_options = {
        "uid": API_NAME,
        "api": API_NAME,
        "class": "test",
        "info": "Hello world binding",
        "version": VERSION,
        "verbose": 9,
        "export": "public",
        "control": api_control_cb,
        "verbs": HELLOWORLD_VERBS,
    }
    if uri is not None:
        api_options["uri"] = uri
        # apiadd() interprets any API config containing "uri" as an import.
        # Use apicreate() explicitly when exporting the locally implemented API.
        return libafb.apicreate(api_options)
    return libafb.apiadd(api_options)


def create_binder(port: int = 1234, verbose: int = 2, rootdir: str = ".") -> Any:
    binder_options = {
        "uid": "helloworld-python",
        "port": port,
        "verbose": verbose,
        "rootdir": rootdir,
    }
    return libafb.binder(binder_options)


def _on_binder_ready(binder: Any, _userdata: Any) -> int:
    libafb.notice(binder, "helloworld-python-binding ready")
    return 0


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--port",
        type=int,
        default=int(os.environ.get("PORT", "1234")),
        help="HTTP/WebSocket port (default: PORT or 1234)",
    )
    parser.add_argument(
        "--verbose",
        type=int,
        default=None,
        help="AFB verbosity level (0-9)",
    )
    parser.add_argument("-v", action="count", default=0, dest="vcount")
    parser.add_argument("--rootdir", default=".")
    parser.add_argument(
        "--api-uri",
        default=None,
        help="Optional native AFB API export URI (for example tcp:*:32123/helloworld)",
    )
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    options = build_argument_parser().parse_args(argv)
    verbose = options.verbose if options.verbose is not None else min(9, 2 + options.vcount * 2)

    binder = create_binder(port=options.port, verbose=verbose, rootdir=options.rootdir)
    create_api(options.api_uri)

    status = libafb.loopstart(binder, _on_binder_ready)
    if status < 0:
        libafb.error(binder, "binder main loop exited with status=%d", status)
        return 1

    libafb.notice(binder, "binder main loop exited with status=%d", status)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
