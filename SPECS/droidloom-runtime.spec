# Repackage official ARM64 release assets, not x86_64 and not a source compile.
# Keep byte-identical Android/host binaries and upstream absolute paths.
# Upstream converter in tools/droidloom-package/src/distros.rs currently targets x86_64.
%global upstream_release 69
%global __os_install_post %{nil}
%global debug_package %{nil}
%global _build_id_links none

Name: droidloom-runtime
Version: 0.1.0
Release: %{upstream_release}.caihong%{?dist}
Summary: Android application runtime and Wayland presenter
License: GPL-3.0-or-later
URL: https://github.com/denialwm/droidloom
Source0: %{url}/releases/download/packages/%{name}-%{version}-%{upstream_release}-aarch64.pkg.tar.zst
# Corresponding upstream source snapshot shipped in SRPM.
Source1: %{url}/releases/download/packages/droidloom-source-%{version}-%{upstream_release}.tar.gz
ExclusiveArch: aarch64
AutoReqProv: no
BuildRequires: coreutils
BuildRequires: tar
BuildRequires: zstd
Requires: droidloom-image = %{version}-%{release}
Requires: glibc >= 2.39
Requires: libgcc
Requires: mesa-libgbm
Requires: libdrm
Requires: libwayland-client
Requires: libwayland-server
Requires: libxkbcommon
Requires: pipewire-libs
Requires: pipewire
Requires: vulkan-loader
Requires: systemd
Requires: polkit
Requires: util-linux
Requires: e2fsprogs
Requires: iproute
Requires: nftables
Requires: iptables-nft
Requires: android-tools
Requires: kmod
Requires: tar
Requires: zstd
Requires: policycoreutils
Recommends: wireplumber
Recommends: mesa-vulkan-drivers
BuildRequires: binutils

%description
Android application runtime and Wayland presenter. This Fedora aarch64 package preserves the official upstream
Android 17/Droidloom preview payload. It is not a device boot image.

%prep
printf '%s  %s\n' f4b2626a5cc3ed2eada80a0edb0fae2893a0f0f8026d9688de5dc7fc385910d6 %{SOURCE0} | sha256sum -c -
printf '%s  %s\n' cb260e470cf85ad83f8b306fc36be54e0a8d8f7ee8ae609a824acadbea07087c %{SOURCE1} | sha256sum -c -
meta=$(tar --zstd -xOf %{SOURCE0} .PKGINFO)
printf '%s\n' "$meta" | grep -Fx 'pkgname = %{name}'
printf '%s\n' "$meta" | grep -Fx 'pkgver = %{version}-%{upstream_release}'
printf '%s\n' "$meta" | grep -Fx 'arch = aarch64'

%build
# The source contains already built upstream ARM64 artifacts.

%install
mkdir -p %{buildroot}
tar --zstd -xf %{SOURCE0} --no-same-owner -C %{buildroot} \
    --exclude=.BUILDINFO --exclude=.MTREE --exclude=.PKGINFO --exclude=usr/share/libalpm
# Use the CIL module from the corresponding upstream source release.
install -d %{buildroot}%{_datadir}/selinux/packages
tar -xOf %{SOURCE1} droidloom/packaging/fedora/droidloom.cil > %{buildroot}%{_datadir}/selinux/packages/droidloom.cil
chmod 0644 %{buildroot}%{_datadir}/selinux/packages/droidloom.cil

%check
for elf in %{buildroot}/usr/bin/droidloom* %{buildroot}/usr/lib/droidloom/droidloom-package-helper; do
    LC_ALL=C readelf -h "$elf" | grep -Eq 'Machine: +AArch64'
    test -x "$elf"
done
test -f %{buildroot}/usr/share/selinux/packages/droidloom.cil
test -f %{buildroot}/usr/lib/systemd/user/droidloom.service
test -f %{buildroot}/usr/lib/systemd/system/droidloomd.service
test -f %{buildroot}/usr/share/droidloom/package.json

%pre
# Stop before replacing files that may still back mounted Android partitions.
[ ! -x /usr/lib/droidloom/droidloom-package-helper ] || /usr/lib/droidloom/droidloom-package-helper before-upgrade

%preun
if [ "$1" -eq 0 ] && [ -x /usr/lib/droidloom/droidloom-package-helper ]; then
    /usr/lib/droidloom/droidloom-package-helper before-remove
fi

%posttrans
# Never switch SELinux to permissive or silently change the host policy mode.
if command -v semodule >/dev/null 2>&1; then
    semodule -X 200 -i /usr/share/selinux/packages/droidloom.cil || echo "Droidloom SELinux policy installation failed; re-try before running in enforcing mode" >&2
fi
/usr/lib/droidloom/droidloom-package-helper after-install

%postun
if [ "$1" -eq 0 ] && command -v semodule >/dev/null 2>&1; then
    semodule -X 200 -r droidloom >/dev/null 2>&1 || :
fi

%files
%license %{_datadir}/licenses/%{name}
%config(noreplace) %{_sysconfdir}/xdg/menus/applications-merged/droidloom.menu
%{_bindir}/droidloom*
%dir /usr/lib/droidloom
/usr/lib/droidloom/droidloom-package-helper
/usr/lib/systemd/system/droidloomd.service
/usr/lib/systemd/user/droidloom*
/usr/lib/udev/rules.d/70-droidloom.rules
%{_datadir}/applications/droidloom-install-apk.desktop
%dir %{_datadir}/denial
%dir %{_datadir}/denial/widget-providers
%{_datadir}/denial/widget-providers/droidloom
%{_datadir}/desktop-directories/droidloom.directory
%doc %{_datadir}/doc/droidloom
%{_datadir}/droidloom
%{_datadir}/polkit-1/actions/org.droidloom.*.policy
%{_datadir}/selinux/packages/droidloom.cil
