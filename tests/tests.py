#!/usr/bin/python3
"""Functional compatibility tests for helloworld-python-binding.

Each test runs in its own child process with a fresh AFB binder, following the
same model as afb-test-py.  The Python helloworld API is created directly in the
child binder, avoiding transport-specific differences from an intermediate TCP
API proxy.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys
import time
import traceback
from typing import Any, Callable

import libafb


class TestFailure(AssertionError):
    pass


def check(condition: bool, message: str) -> None:
    if not condition:
        raise TestFailure(message)


def check_reply(response: Any, expected: Any, context: str) -> None:
    """Check the application payload while tolerating AFB reply metadata."""
    check(
        response.status == 0,
        f"{context} failed with status {response.status}: {response.args!r}",
    )
    check(len(response.args) >= 1, f"{context} returned no payload: {response.args!r}")
    check(
        response.args[0] == expected,
        f"{context} -> {response.args!r}, expected payload {expected!r}",
    )


def _add_binding_import_path() -> None:
    """Make the Python service importable from either source or redtest RPM."""
    here = Path(__file__).resolve()
    candidates = [here.parents[1]]

    override = os.environ.get("HELLOWORLD_PYTHON_BINDING")
    if override:
        appdir = Path(override).resolve().parents[1]
        candidates.insert(0, appdir / "lib" / "python")

    candidates.append(
        Path("/usr/redpesk/helloworld-python-binding/lib/python")
    )

    for candidate in candidates:
        if (candidate / "helloworld_python_binding").is_dir():
            sys.path.insert(0, str(candidate))
            return

    raise ImportError("cannot locate helloworld_python_binding package")


_add_binding_import_path()
from helloworld_python_binding.binding import create_api  # noqa: E402


def test_hello(binder: Any) -> None:
    r = libafb.callsync(binder, "helloworld", "hello")
    check_reply(r, "Hello world!", "default hello")

    r = libafb.callsync(binder, "helloworld", "hello")
    check_reply(r, "Hello world!", "repeated hello")

    r = libafb.callsync(binder, "helloworld", "hello", "you")
    check_reply(r, "Hello you!", "string hello")

    r = libafb.callsync(binder, "helloworld", "hello", 42)
    check_reply(r, "Hello 42!", "integer hello")

    # In-process calls preserve distinct AFB arguments, matching the C/Rust
    # compatibility tests: hello consumes only the first argument.
    r = libafb.callsync(binder, "helloworld", "hello", 42, 43)
    check_reply(r, "Hello 42!", "multi-arg hello")

    r = libafb.callsync(binder, "helloworld", "hello", {"ok": 1})
    check_reply(r, 'Hello {"ok":1}!', "object hello")

    r = libafb.callsync(binder, "helloworld", "hello", 3.14)
    check_reply(r, "Hello               3.14!", "float hello")

    r = libafb.callsync(binder, "helloworld", "hello", [1, 2, 3])
    check_reply(r, "Hello [1,2,3]!", "array hello")

    r = libafb.callsync(binder, "helloworld", "hello", 2**63 - 1)
    check_reply(r, "Hello " + str(2**63 - 1) + "!", "i64 max hello")

    r = libafb.callsync(binder, "helloworld", "hello", -(2**63))
    check_reply(r, "Hello " + str(-(2**63)) + "!", "i64 min hello")

    r = libafb.callsync(binder, "helloworld", "hello", "a" * 200)
    check_reply(r, r.args[0], "long hello")
    check(
        len(r.args[0].encode("utf-8")) == 99,
        "hello reply must be limited to 99 bytes",
    )


def test_hello_limits(binder: Any) -> None:
    for value in (2**63, 2**64 - 1):
        try:
            libafb.callsync(binder, "helloworld", "hello", value)
        except (OverflowError, ValueError):
            continue
        raise TestFailure(f"out-of-range integer {value} was accepted")


def test_sum(binder: Any) -> None:
    cases = [
        ([1, 2, 3, 4], 10),
        ([0, -10], -10),
        ([2**40], 2**40),
        ([2**63 - 1], 2**63 - 1),
        ([-(2**63)], -(2**63)),
        ([], 0),
    ]
    for arg, expected in cases:
        r = libafb.callsync(binder, "helloworld", "sum", arg)
        check_reply(r, expected, f"sum({arg!r})")

    r = libafb.callsync(binder, "helloworld", "sum")
    check(r.status < 0, "sum without argument must fail")

    r = libafb.callsync(binder, "helloworld", "sum", 42)
    check(r.status < 0, "sum with non-array argument must fail")

    r = libafb.callsync(binder, "helloworld", "sum", [1, "2"])
    check(r.status < 0, "sum with non-integer item must fail")

    for value in (2**63, 2**64):
        try:
            r = libafb.callsync(binder, "helloworld", "sum", [value])
        except (OverflowError, ValueError):
            continue
        check(r.status < 0, f"sum accepted out-of-range integer {value}")


def test_info(binder: Any) -> None:
    r = libafb.callsync(binder, "helloworld", "info")
    check(r.status == 0, f"info failed with status {r.status}: {r.args!r}")
    check(len(r.args) >= 1, "info returned no payload")

    info = r.args[0]
    check(isinstance(info, dict), f"info payload is not an object: {info!r}")

    metadata = info.get("metadata", {})
    check(metadata.get("uid") == "helloworld", f"unexpected info metadata: {metadata!r}")
    check(metadata.get("info") == "Hello world binding", f"unexpected API info: {metadata!r}")

    groups = info.get("groups", [])
    verbs = [
        verb.get("verb")
        for group in groups
        if isinstance(group, dict)
        for verb in group.get("verbs", [])
        if isinstance(verb, dict)
    ]
    check("hello" in verbs and "sum" in verbs, f"info does not describe hello/sum: {verbs!r}")


def test_event(binder: Any) -> None:
    received: list[tuple[str, tuple[Any, ...]]] = []

    def on_event(*args: Any) -> None:
        # afb-libpython event callback layout:
        # capsule, event-name, userdata, *payload
        _capsule, event_name, _userdata, *payload = args
        received.append((event_name, tuple(payload)))

    libafb.evthandler(
        binder,
        {
            "uid": "helloworld-verb-called-test",
            "pattern": "helloworld/verb_called",
            "callback": on_event,
        },
        None,
    )

    check_reply(
        libafb.callsync(binder, "helloworld", "hello", "event"),
        "Hello event!",
        "event hello",
    )
    check_reply(
        libafb.callsync(binder, "helloworld", "sum", [1]),
        1,
        "event sum",
    )

    # Event delivery is asynchronous.  As in afb-test-py's
    # assertEventEmitted(), give the AFB dispatcher a short window to run the
    # callback after the request that emitted the event has completed.
    deadline = time.monotonic() + 0.2
    while len(received) < 2 and time.monotonic() < deadline:
        time.sleep(0.01)

    check(len(received) >= 2, f"expected at least 2 verb_called events, got {received!r}")
    payloads = [item for _name, data in received for item in data]
    check("hello" in payloads, f"hello event payload missing: {received!r}")
    check("sum" in payloads, f"sum event payload missing: {received!r}")


TESTS: list[tuple[str, Callable[[Any], None]]] = [
    ("hello", test_hello),
    ("hello limits", test_hello_limits),
    ("sum", test_sum),
    ("info", test_info),
    ("verb_called event", test_event),
]


def run_one_test(name: str, callback: Callable[[Any], None]) -> tuple[str, bool, str]:
    """Run one test in a fresh process and AFB event loop."""
    read_fd, write_fd = os.pipe()
    pid = os.fork()

    if pid == 0:
        os.close(read_fd)
        result = {"name": name, "ok": True, "details": ""}

        try:
            binder = libafb.binder(
                {
                    "uid": f"helloworld-python-test-{os.getpid()}",
                    "verbose": 0,
                    "rootdir": ".",
                    "port": 0,
                }
            )
            create_api()

            def test_callback(_binder: Any, _userdata: Any) -> int:
                try:
                    callback(binder)
                except Exception as exc:
                    result["ok"] = False
                    result["details"] = f"{exc}\n{traceback.format_exc()}"
                return 1

            status = libafb.loopstart(binder, test_callback, None)
            if status < 0 and result["ok"]:
                result["ok"] = False
                result["details"] = f"loopstart returned {status}"
        except Exception as exc:
            result["ok"] = False
            result["details"] = f"{exc}\n{traceback.format_exc()}"

        os.write(write_fd, json.dumps(result).encode("utf-8"))
        os.close(write_fd)
        os._exit(0)

    os.close(write_fd)
    with os.fdopen(read_fd, "r", encoding="utf-8") as pipe:
        payload = pipe.read()
    _, wait_status = os.waitpid(pid, 0)

    if not payload:
        return (
            name,
            False,
            f"test process exited without result (wait status {wait_status})",
        )

    result = json.loads(payload)
    return result["name"], bool(result["ok"]), result["details"]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tap", action="store_true")
    args = parser.parse_args()

    results = [run_one_test(name, callback) for name, callback in TESTS]
    failures = [item for item in results if not item[1]]

    if args.tap:
        print("TAP version 13")
        print(f"1..{len(results)}")
        for index, (name, ok, details) in enumerate(results, 1):
            print(f"{'ok' if ok else 'not ok'} {index} - {name}")
            if not ok:
                for line in details.rstrip().splitlines():
                    print(f"# {line}")
    else:
        for name, ok, details in results:
            print(f"{'PASS' if ok else 'FAIL'}: {name}")
            if not ok:
                print(details)
        print(f"\n{len(results) - len(failures)}/{len(results)} tests passed")

    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
