%{!?rootfs_commit:%global rootfs_commit b931494f3d2190dc007bd9e92a1a4556570e6261}
%global rootfs_name caihong-linux-rootfs-%{rootfs_commit}

Name:           caihong-device-support
Version:        0.1.0
Release:        107.caihong%{?dist}
Summary:        OnePlus Pad Pro Caihong device services and udev rules
License:        GPL-2.0-or-later
URL:            https://github.com/FairyBand/caihong-linux-rootfs
Source0:        https://github.com/FairyBand/caihong-linux-rootfs/archive/%{rootfs_commit}.tar.gz
Source2:        90-caihong-device-support.preset
Source3:        90-caihong-copr.repo

BuildRequires:  desktop-file-utils
BuildRequires:  systemd-rpm-macros
Requires:       bash
Requires:       bluez
Requires:       coreutils
Requires:       dnsmasq
Requires:       hostapd
Requires:       iw
Requires:       kmod
Requires:       NetworkManager
Requires:       caihong-qbootctl
Requires:       systemd
Requires:       util-linux
Requires:       python3-gobject
Requires:       iproute
Requires:       libkscreen
Requires:       kf6-kconfig
Requires:       python3-gobject-base
Requires:       plasma-keyboard
Requires:       fcitx5
Requires:       python3
BuildRequires:  python3
BuildRequires:  python3-gobject-base
Requires:       v4l-utils
BuildRequires:  gcc
BuildRequires:  openssl-devel

%description
Device-specific userspace integration for the OnePlus Pad Pro Caihong Fedora
image: Pogo input rules, hardware MAC setup, Bluetooth startup, Bluetooth
keyboard compatibility, hotspot, flashlight, pen pairing/charging, root filesystem growth and boot-slot tools.
SELinux policy is deliberately not included yet; the first Fedora image is
expected to collect AVC records in permissive mode.

%prep
%setup -q -n %{rootfs_name}

%build
%{__cc} %{optflags} %{?__global_ldflags} -o caihong-nvram-mac tools/caihong-nvram-mac.c -lcrypto

%install
install -Dpm 0755 caihong-nvram-mac %{buildroot}%{_prefix}/local/libexec/caihong-nvram-mac
install -Dpm 0644 %{SOURCE3} %{buildroot}%{_sysconfdir}/dnf/repos.override.d/90-caihong-copr.repo
install -Dpm 0644 %{SOURCE2} %{buildroot}%{_prefix}/lib/systemd/system-preset/90-caihong-device-support.preset
python3 scripts/stage-fedora-device.py rootfs/caihong %{buildroot} device-files

%check
python3 scripts/test-lockscreen-vkbd.py
desktop-file-validate %{buildroot}%{_datadir}/applications/caihong-switch-to-android.desktop
test -x %{buildroot}%{_prefix}/local/sbin/caihong-lockscreen-vkbd
test -f %{buildroot}%{_unitdir}/caihong-greeter-autosleep.service

%post
%systemd_post caihong-bluetooth-autostart.service caihong-grow-rootfs.service caihong-hardware-mac.service caihong-keyboard.service caihong-mark-boot-successful.service caihong-pen-autoconnect.timer caihong-pen-charge.timer caihong-pen-pair.timer caihong-perf-tune.service caihong-resume.service caihong-charge.service caihong-greeter-autosleep.service
udevadm control --reload-rules >/dev/null 2>&1 || :

%preun
%systemd_preun caihong-bluetooth-autostart.service caihong-grow-rootfs.service caihong-hardware-mac.service caihong-keyboard.service caihong-mark-boot-successful.service caihong-pen-autoconnect.timer caihong-pen-charge.timer caihong-pen-pair.timer caihong-perf-tune.service caihong-resume.service caihong-charge.service caihong-greeter-autosleep.service

%files -f device-files
%license LICENSE

%changelog
* Sun Nov 01 2026 fairyband <zl3004431@gmail.com> - 0.1.0-105.caihong
- Track rootfs fedora at d034c7869ea6, which contains the keyboard service,
  pen-module path and user-slice scheduling weights.
* Sun Nov 01 2026 fairyband <zl3004431@gmail.com> - 0.1.0-104.caihong
- Load the pen power module from the active module tree and inherit the
  upstream Bluetooth keyboard compatibility service and interactive scheduling
  weights.
* Thu Oct 22 2026 fairyband <zl3004431@gmail.com> - 0.1.0-103.caihong
- Track rootfs fedora at 9d2cec55bc66.
* Sun Oct 18 2026 fairyband <zl3004431@gmail.com> - 0.1.0-101.caihong
- Build from the FairyBand fork, fedora branch (rootfs/caihong).
- Give the Caihong Copr repository priority 10 so its packages always win over
  same-named Fedora packages.

* Fri Oct 16 2026 Caihong Maintainers <caihong@example.invalid> - 0.1.0-100.caihong
- Package non-SELinux Caihong device services and udev integration.
