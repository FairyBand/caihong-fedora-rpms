%{!?rootfs_commit:%global rootfs_commit b931494f3d2190dc007bd9e92a1a4556570e6261}
%global ppd_commit 1a151ccd8bb42c050960f65ca3dee31effde6b36
Name: power-profiles-daemon
Version: 0.30
Release: 100.caihong%{?dist}
Epoch: 1
Summary: Power Profiles Daemon with Qualcomm Caihong CPU and GPU policies
License: GPL-3.0-or-later
URL: https://gitlab.freedesktop.org/upower/power-profiles-daemon
Source0: %{url}/-/archive/%{ppd_commit}/power-profiles-daemon-%{ppd_commit}.tar.gz
Source1: https://github.com/FairyBand/caihong-linux-rootfs/archive/%{rootfs_commit}.tar.gz
BuildRequires: gcc
BuildRequires: meson
BuildRequires: ninja-build
BuildRequires: patch
BuildRequires: python3
Requires: python3-gobject-base
BuildRequires: pkgconfig(glib-2.0)
BuildRequires: pkgconfig(gio-unix-2.0)
BuildRequires: pkgconfig(gudev-1.0)
BuildRequires: pkgconfig(upower-glib)
BuildRequires: pkgconfig(polkit-gobject-1)
BuildRequires: pkgconfig(systemd)
BuildRequires: systemd-rpm-macros
Requires: python3
Requires: python3-gobject-base
Provides: ppd-service
Obsoletes: tuned-ppd
Conflicts: tuned-ppd

%description
Upstream PPD with the Caihong Qualcomm CPU/GPU frequency policy patch.

%prep
%setup -q -n power-profiles-daemon-%{ppd_commit}
tar -xzf %{SOURCE1} --wildcards --strip-components=1 '*/packaging/power-profiles-daemon-caihong/0001-qcom-cpufreq.patch'
patch -p1 < packaging/power-profiles-daemon-caihong/0001-qcom-cpufreq.patch

%build
%meson --libexecdir=lib -Dtests=false -Dgtk_doc=false -Dmanpage=disabled -Dbashcomp=disabled -Dpylint=disabled
%meson_build

%install
%meson_install

%check
grep -aq qcom_cpufreq %{buildroot}/usr/lib/power-profiles-daemon

%post
%systemd_post power-profiles-daemon.service
%preun
%systemd_preun power-profiles-daemon.service
%postun
%systemd_postun_with_restart power-profiles-daemon.service

%files
%license COPYING
%{_prefix}/lib/power-profiles-daemon
%{_bindir}/powerprofilesctl
%{_unitdir}/power-profiles-daemon.service
%{_datadir}/dbus-1/system.d/*.conf
%{_datadir}/dbus-1/system-services/*.service
%{_datadir}/polkit-1/actions/power-profiles-daemon.policy
