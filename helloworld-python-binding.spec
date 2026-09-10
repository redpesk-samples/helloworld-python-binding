%global debug_package %{nil}

Name:    helloworld-python-binding
Version: 2.0.0
Release: 1%{?dist}
License: Apache-2.0
Summary: Python helloworld service used in redpesk
URL:     https://github.com/redpesk-samples/helloworld-python-binding
Source:  %{name}-%{version}.tar.gz

%global _afmappdir %{_prefix}/redpesk
%global appdir %{_afmappdir}/%{name}
%global redtest_dir %{_libexecdir}/redtest/%{name}

BuildRequires: python3

Requires: python3
Requires: afb-libpython

%description
Provides the Python implementation of the redpesk helloworld API. It exposes
hello, sum, the automatically generated info verb and the verb_called event.

%package redtest
Summary: redtest package for %{name}
Requires: %{name} = %{version}-%{release}
Requires: python3
Requires: afb-libpython
%description redtest
Functional redtest package for the Python helloworld service.

%prep
%autosetup

%build
python3 -m compileall -q helloworld_python_binding

%install
# Install the native application and Python package.
install -Dm755 bin/helloworld-python-binding \
  %{buildroot}%{appdir}/bin/helloworld-python-binding
install -Dm644 helloworld_python_binding/__init__.py \
  %{buildroot}%{appdir}/lib/python/helloworld_python_binding/__init__.py
install -Dm644 helloworld_python_binding/__main__.py \
  %{buildroot}%{appdir}/lib/python/helloworld_python_binding/__main__.py
install -Dm644 helloworld_python_binding/binding.py \
  %{buildroot}%{appdir}/lib/python/helloworld_python_binding/binding.py
install -Dm644 rpconfig/manifest.yml \
  %{buildroot}%{appdir}/.rpconfig/manifest.yml

# Install redtest scripts.
install -Dm755 redtest/run-redtest \
  %{buildroot}%{redtest_dir}/run-redtest
install -Dm644 tests/tests.py \
  %{buildroot}%{redtest_dir}/tests.py

%files
%defattr(-,root,root)
%license LICENSE
%doc README.md CHANGELOG
%dir %{appdir}
%{appdir}/bin/
%{appdir}/lib/
%{appdir}/.rpconfig/

%files redtest
%defattr(-,root,root)
%{redtest_dir}/run-redtest
%{redtest_dir}/tests.py
