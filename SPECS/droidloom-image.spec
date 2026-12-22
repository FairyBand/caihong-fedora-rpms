# Repackage official ARM64 release assets, not x86_64 and not a source compile.
# Keep byte-identical Android/host binaries and upstream absolute paths.
# Upstream converter in tools/droidloom-package/src/distros.rs currently targets x86_64.
%global upstream_release 69
%global __os_install_post %{nil}
%global debug_package %{nil}
%global _build_id_links none

Name: droidloom-image
Version: 0.1.0
Release: %{upstream_release}.caihong%{?dist}
Summary: Android runtime components for Droidloom
License: GPL-3.0-or-later AND LicenseRef-Android AND LicenseRef-Mesa
URL: https://github.com/denialwm/droidloom
Source0: %{url}/releases/download/packages/%{name}-%{version}-%{upstream_release}-aarch64.pkg.tar.zst
# Corresponding upstream source snapshot shipped in SRPM.
Source1: %{url}/releases/download/packages/droidloom-source-%{version}-%{upstream_release}.tar.gz
ExclusiveArch: aarch64
AutoReqProv: no
BuildRequires: coreutils
BuildRequires: tar
BuildRequires: zstd
Requires: droidloom-base = 0.1.0-49.caihong%{?dist}

%description
Android runtime components for Droidloom. This Fedora aarch64 package preserves the official upstream
Android 17/Droidloom preview payload. It is not a device boot image.

%prep
printf '%s  %s\n' ff4955ce3d4c69d4b420bdc65264e0acd4ef8d33445f6f4ce2fa91c3ec38d280 %{SOURCE0} | sha256sum -c -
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

%check
test "$(readlink %{buildroot}/usr/lib/droidloom/current)" = runtime
test -s %{buildroot}/usr/lib/droidloom/images/images/vendor.raw.img
test -s %{buildroot}/usr/lib/droidloom/runtime/bin/surfaceflinger
test -d %{buildroot}/usr/lib/droidloom/runtime/framework/oat/arm64
test ! -d %{buildroot}/usr/lib/droidloom/runtime/framework/oat/x86_64

%pre
# Stop before replacing files that may still back mounted Android partitions.
[ ! -x /usr/lib/droidloom/droidloom-package-helper ] || /usr/lib/droidloom/droidloom-package-helper before-upgrade

%preun
if [ "$1" -eq 0 ] && [ -x /usr/lib/droidloom/droidloom-package-helper ]; then
    /usr/lib/droidloom/droidloom-package-helper before-upgrade
fi

%files
%license %{_datadir}/licenses/%{name}
%dir /usr/lib/droidloom
/usr/lib/droidloom/current
%dir /usr/lib/droidloom/images
%dir /usr/lib/droidloom/images/images
/usr/lib/droidloom/images/images/vendor.raw.img
/usr/lib/droidloom/runtime
/usr/lib/droidloom/storage
