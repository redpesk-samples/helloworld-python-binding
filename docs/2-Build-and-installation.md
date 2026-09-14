# Build and installation

## Prerequisites

Two development setups can be used with this sample:

- the redpesk SDK container, which provides an isolated OCI-based development environment;
- a redpesk framework built and installed locally from sources.

For the container-based setup, see the [SDK container overview](https://docs.redpesk.bzh/docs/en/master/redpesk-os/sdk-container/docs/0-overview.html) and follow the [SDK container setup](https://docs.redpesk.bzh/docs/en/master/redpesk-os/sdk-container/docs/1-setup.html).

For a host installation, follow [Build framework on your computer](https://docs.redpesk.bzh/docs/en/master/redpesk-os/host-build/README.html) to build and install the AFB runtime and development environment from sources.

The runtime dependencies are:

- Python 3;
- `afb-libpython`.

For binder usage, see [Getting the binder](https://docs.redpesk.bzh/docs/en/master/redpesk-os/afb-binder/afb-getting.html).

No project-specific compilation is required to run the service directly from the Python sources. See [Configuration and usage](./3-Configuration-and-usage.html) for the source-tree workflow.

## Build the RPM package

RPM builds are handled by the redpesk factory tooling. The repository GitLab CI build job uses the official redpesk factory CI template and builds the package from `helloworld-python-binding.spec`.

The same package can be built through a redpesk factory or a configured [redpesk local builder](https://docs.redpesk.bzh/docs/en/master/getting_started/local_builder_quickstart/docs/quickstart/0_quick-installation.html).

When using an RPM-based redpesk development environment, install the package build dependencies with:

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
/usr/redpesk/helloworld-python-binding/lib/helloworld_python_binding/
```

To verify the installed files, run:

```bash
rpm -ql helloworld-python-binding
```

For package deployment on a redpesk target, refer to the [redpesk application deployment documentation](https://docs.redpesk.bzh/docs/en/master/getting_started/docs/deployment.html).
