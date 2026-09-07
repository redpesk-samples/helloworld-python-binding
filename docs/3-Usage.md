# Usage

Start the service:

```bash
export PORT=1234
./bin/helloworld-python-binding -vvv
```

Then call the API from another terminal:

```bash
afb-client -H localhost:${PORT}/api helloworld hello
afb-client -H localhost:${PORT}/api helloworld hello Python
afb-client -H localhost:${PORT}/api helloworld sum '[1,2,3,4]'
afb-client -H localhost:${PORT}/api helloworld info
```

`hello` and `sum` ensure that the caller is subscribed to
`helloworld/verb_called` before publishing the event.

Run the compatibility tests with:

```bash
./tests/run.sh
```
