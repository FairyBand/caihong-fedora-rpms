# Repackage official ARM64 release assets, not x86_64 and not a source compile.
# Keep byte-identical Android/host binaries and upstream absolute paths.
# Upstream converter in tools/droidloom-package/src/distros.rs currently targets x86_64.
%global upstream_release 49
%global __os_install_post %{nil}
%global debug_package %{nil}
%global _build_id_links none

Name: droidloom-base
Version: 0.1.0
Release: %{upstream_release}.caihong%{?dist}
Summary: Android base system partitions for Droidloom
License: GPL-3.0-or-later AND LicenseRef-Android AND Apache-2.0
URL: https://github.com/denialwm/droidloom
Source0: %{url}/releases/download/packages/%{name}-%{version}-%{upstream_release}-aarch64.pkg.tar.zst
# Corresponding upstream source snapshot shipped in SRPM.
Source1: %{url}/releases/download/packages/droidloom-source-%{version}-%{upstream_release}.tar.gz
ExclusiveArch: aarch64
AutoReqProv: no
BuildRequires: coreutils
BuildRequires: tar
BuildRequires: zstd


%description
Android base system partitions for Droidloom. This Fedora aarch64 package preserves the official upstream
Android 17/Droidloom preview payload. It is not a device boot image.

%prep
printf '%s  %s\n' 40712a6eb1bcc451c8c4bdd2ca5b2951f845d041c4746a4bb2a07b3259b49473 %{SOURCE0} | sha256sum -c -
printf '%s  %s\n' 47f368ce837f7411c984949f74d7b94064d5b0bf226cfa5aebb13c1e97d05704 %{SOURCE1} | sha256sum -c -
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
cd %{buildroot}/usr/lib/droidloom/images/images
printf '%s  %s\n' \
  376a439a8ce38d74f0f5993ce679f2cc13059d91f10270abe6da8f6ff7fe7513 product.img \
  7f55209f19dcad75f68e86322484b6c63a389d2b9e6a911ecec4515113644327 system.img \
  ae33e66aea99f1381810c640a63d0e6dfc6015d6dad67c736351210ff68beb20 system_ext.img | sha256sum -c -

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
%dir /usr/lib/droidloom/images
%dir /usr/lib/droidloom/images/images
/usr/lib/droidloom/images/images/product.img
/usr/lib/droidloom/images/images/system.img
/usr/lib/droidloom/images/images/system_ext.img
