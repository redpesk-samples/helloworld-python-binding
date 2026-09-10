# Configuration and usage

## Runtime configuration

`helloworld-python-binding` creates and starts its own `libafb` binder. The default HTTP/WebSocket port is `1234`.

The port can be selected with the command line:

```bash
./bin/helloworld-python-binding --port 1234 -vvv
```

or with the `PORT` environment variable:

```bash
export PORT=1234
./bin/helloworld-python-binding -vvv
```

The default AFB verbosity level is `2`. Each `-v` increases it by one level, up to `9`; use `--verbose LEVEL` to select an exact level.

When installed as a redpesk package, `.rpconfig/manifest.yml` declares a native application target and the provided `helloworld` API.

## Run the installed service

Start the packaged application with:

```bash
/usr/redpesk/helloworld-python-binding/bin/helloworld-python-binding --port 1234 -vvv
```

## Call the API

Use `afb-client` from another terminal.

Call `hello` without an argument:

```bash
afb-client -H localhost:1234/api helloworld hello
```

The reply contains:

```text
Hello world!
```

Call `hello` with a value:

```bash
afb-client -H localhost:1234/api helloworld hello Python
```

The reply contains:

```text
Hello Python!
```

Call `sum` with a JSON array of integers:

```bash
afb-client -H localhost:1234/api helloworld sum '[1,2,3,4]'
```

The returned value is `10`.

The complete request and response contract is described in the [Api reference](./4-Api-reference.html).

## Events

Calls to `hello` and `sum` subscribe the caller to `helloworld/verb_called` before publishing the event. AFB subscription is idempotent, so repeating the operation does not require additional session state in the Python service.

For example, calling `hello` produces an event whose payload is the called verb name:

```json
{
  "event": "helloworld/verb_called",
  "data": "hello"
}
```

## Native API URI

The optional `--api-uri` argument exports the locally implemented API through a native AFB URI. For example:

```bash
./bin/helloworld-python-binding --api-uri 'tcp:*:32123/helloworld' -vvv
```

Without this option, the API is created directly in the local binder.

## Running on a redpesk target

The same RPM can be installed on a compatible redpesk target. Target provisioning and package deployment are platform-level operations and are intentionally not duplicated here:

- [Application deployment](https://docs.redpesk.bzh/docs/en/master/getting_started/docs/deployment.html)
- [Booting a redpesk image with QEMU](https://docs.redpesk.bzh/docs/en/master/download/boards/docs/boards/qemu.html)

## Troubleshooting

Verify that the runtime packages and installed files are present:

```bash
rpm -q python3 afb-libpython
rpm -ql helloworld-python-binding
```

Increase the AFB verbosity when diagnosing API creation or request handling issues:

```bash
./bin/helloworld-python-binding -vvv
```
