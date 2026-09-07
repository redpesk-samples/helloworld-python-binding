# Installation

## From package

```bash
dnf install helloworld-python-binding
```

The runtime requires Python 3 and `afb-libpython`.

## From sources

```bash
git clone https://github.com/redpesk-samples/helloworld-python-binding.git
cd helloworld-python-binding
sudo dnf install python3 afb-libpython
./bin/helloworld-python-binding -vvv
```

The project has no compiled source of its own. The native `libafb` Python
extension is provided by the `afb-libpython` package.
