# helloworld-python-binding

Python implementation of the redpesk `helloworld-binding` sample using
[`afb-libpython`](https://github.com/redpesk-common/afb-libpython).

The application contract is aligned with the C and Rust projects:

- API: `helloworld`
- verbs: `info`, `hello`, `sum`
- event: `helloworld/verb_called`
- automatic subscription of the calling client/session before each event push
- equivalent `hello` formatting and 99-byte reply limit
- equivalent `sum` validation and signed 64-bit wrapping semantics

`afb-libpython` creates an `info` verb automatically from the API and verb
metadata. Consequently this project does not register an explicit `info`
callback: doing so would make `afb-libpython` reject the API because `info`
already exists. This is the only intentional API-description difference from
the C/Rust implementations: `afb-libpython` owns the generated `info` payload.

## Dependencies

On a redpesk SDK or target:

```bash
sudo dnf install python3 afb-libpython
```

For functional tests, the same packages are sufficient; the test client also
uses `libafb` from `afb-libpython`.

## Run from the source tree

```bash
./bin/helloworld-python-binding --port 1234 -vvv
```

or:

```bash
python3 -m helloworld_python_binding --port 1234 -vvv
```

The port can also be selected with the `PORT` environment variable.

Example calls:

```bash
afb-client -H localhost:1234/api helloworld hello
afb-client -H localhost:1234/api helloworld hello Python
afb-client -H localhost:1234/api helloworld sum '[1,2,3,4]'
afb-client -H localhost:1234/api helloworld info
```

Expected results include `Hello world!`, `Hello Python!`, and `10`.
Calls to `hello` and `sum` also push `helloworld/verb_called` with the called
verb name as event payload.

## Tests

The functional test starts the Python binding in a child process, imports its
`helloworld` API over AFB TCP from a second `libafb` binder, and exercises the
same `hello`/`sum` cases as the C/Rust projects plus the generated `info` verb.

```bash
./tests/run.sh
```

TAP output, as used by redtest:

```bash
python3 tests/tests.py --tap
```

## RPM

The repository contains `helloworld-python-binding.spec`.

The main package installs:

```text
/usr/redpesk/helloworld-python-binding/bin/helloworld-python-binding
/usr/redpesk/helloworld-python-binding/lib/python/helloworld_python_binding/
/usr/redpesk/helloworld-python-binding/.rpconfig/manifest.yml
```

The manifest uses a redpesk native application target because the Python
implementation embeds/starts `libafb` itself rather than producing a loadable
`.so` binding.
