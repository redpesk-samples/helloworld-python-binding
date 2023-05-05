%global debug_package %{nil}

Name: helloworld-python-binding
Version: 0.0.0
Release: 0%{?dist}
Summary:  A package for the HelloWorld Binding in Python3

License: Apache 2.0
URL: http://git.ovh.iot/redpesk/redpesk-samples/helloworld-python-binding.git
Source0: %{name}-%{version}.tar.gz

BuildRequires:  python3
BuildRequires:  python3-setuptools
BuildRequires:  python3-rpm-macros

Requires:       python3-devel
Requires:       afb-libpython
Requires:       afb-ui-devtools

%description
A package for the HelloWorld Binding in Python3.

%prep
%setup -q

%build
python3 setup.py build

%install
rm -rf %{buildroot}
python3 setup.py install --single-version-externally-managed -O1 --root=$RPM_BUILD_ROOT --record=INSTALLED_FILES
mkdir -p %{buildroot}%{_unitdir}/
mkdir -p %{buildroot}%{_sysconfdir}/redpesk/helloworld-python-binding/
mkdir -p %{buildroot}%{_datadir}/helloworld-python-binding/

%clean
rm -rf %{buildroot}

%files
%defattr(-,root,root,-)
%doc README.md
%license LICENSE
%dir %{_sysconfdir}/redpesk/helloworld-python-binding/
%{python3_sitelib}/helloworld_python_binding
%{python3_sitelib}/helloworld_python_binding-*.egg-info

%changelog
