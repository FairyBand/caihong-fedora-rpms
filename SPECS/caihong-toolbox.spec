%global commit 8ff9b1dd9c3ef19d7d3dbf18e652a355fe870a31
Name: caihong-toolbox
Version: 0.1.0
Release: 101.caihong%{?dist}
Summary: OnePlus Pad Pro upstream hardware management toolbox
# No explicit license declaration in this upstream snapshot.
License: LicenseRef-Caihong-Toolbox
URL: https://github.com/Osilvfe/caihong-toolbox
Source0: %{url}/archive/%{commit}/caihong-toolbox-%{commit}.tar.gz
BuildArch: noarch
BuildRequires: make
BuildRequires: python3-pytest
BuildRequires: python3-pyside6
BuildRequires: python3-gobject
Requires: python3-pyside6
Requires: python3-gobject
Requires: caihong-device-support
Requires: polkit
Requires: power-profiles-daemon

%description
Upstream Qt hardware management, diagnostics, pen and charging controls.

%prep
%setup -q -n caihong-toolbox-%{commit}
%build
%install
make DESTDIR=%{buildroot} install

%check
# pytest 9 requires the basetemp parent to exist; give upstream make a
# writable build directory scoped to the unpacked RPM source tree.
mkdir -p "$PWD/.rpm-tests"
make check BUILD_DIR="$PWD/.rpm-tests"

%files
%{_bindir}/caihong-toolbox
%{_prefix}/lib/caihong-toolbox/
%{_unitdir}/caihong-toolbox.service
%{_datadir}/dbus-1/system-services/org.caihong.Toolbox1.service
%{_datadir}/dbus-1/system.d/org.caihong.Toolbox1.conf
%{_datadir}/polkit-1/actions/org.caihong.toolbox.policy
%{_datadir}/applications/caihong-toolbox.desktop
%{_datadir}/icons/hicolor/scalable/apps/caihong-toolbox.svg
%{_docdir}/caihong-toolbox/
