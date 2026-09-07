# Helloworld Python service

## Architecture

`helloworld-python-binding` implements the same public `helloworld` AFB API as
the C and Rust samples, but uses `afb-libpython` to instantiate the binder and
API directly from Python.

The service exposes:

- `hello`: converts the first argument to text and replies `Hello <value>!`;
- `sum`: sums one JSON array containing signed 64-bit integers;
- `info`: generated automatically by `afb-libpython` from API metadata;
- `helloworld/verb_called`: emitted by `hello` and `sum`, carrying the called
  verb name.

![Helloworld Architecture](./images/helloworld.png)
