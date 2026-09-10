# Build and installation

## Prerequisites

The recommended development environment is the redpesk SDK, which provides the AFB runtime and the packages required by the sample.

For more information, see [Setup your build host](https://docs.redpesk.bzh/docs/en/master/getting_started/host-configuration/docs/1-Setup-your-build-host.html) and [Getting the binder](https://docs.redpesk.bzh/docs/en/master/redpesk-os/afb-binder/afb-getting.html) in the official redpesk documentation.

The runtime dependencies are:

- Python 3;
- `afb-libpython`.

When the redpesk source repositories are configured, the RPM build dependencies can be installed with:

```bash
dnf builddep helloworld-python-binding
```

## Install from packages

On a system configured with the appropriate redpesk repositories, install the service with:

```bash
dnf install helloworld-python-binding
```

The packaged application is installed under:

```text
/usr/redpesk/helloworld-python-binding/
```

Its launcher is located at:

```text
/usr/redpesk/helloworld-python-binding/bin/helloworld-python-binding
```

The Python package is installed under:

```text
/usr/redpesk/helloworld-python-binding/lib/python/helloworld_python_binding/
```

To verify the installed files, run:

```bash
rpm -ql helloworld-python-binding
```

For package deployment on a redpesk target, refer to the [redpesk application deployment documentation](https://docs.redpesk.bzh/docs/en/master/getting_started/docs/deployment.html).

## Run from sources

No project-specific compilation is required. Clone the project and start the launcher directly:

```bash
git clone https://github.com/redpesk-samples/helloworld-python-binding.git
cd helloworld-python-binding
./bin/helloworld-python-binding -vvv
```

The package can also be started as a Python module:

```bash
python3 -m helloworld_python_binding -vvv
```

## Validate Python sources

The Python files can be byte-compiled without starting the service:

```bash
python3 -m compileall -q helloworld_python_binding tests
python3 -m py_compile bin/helloworld-python-binding
```

The repository helper performs these checks as part of the lint step:

```bash
make lint
```
