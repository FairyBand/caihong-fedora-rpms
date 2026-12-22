%{!?rootfs_commit:%global rootfs_commit b931494f3d2190dc007bd9e92a1a4556570e6261}
%global __os_install_post %{nil}
%global debug_package %{nil}
%global _build_id_links none
%global __requires_exclude ^lib(base|cutils|log|crypto|ssl|protobuf)\\.so\\.(0|32).*$
%global __provides_exclude_from ^/usr/lib/caihong-adbd/.*$
Name: caihong-adbd
Version: 34.0.5
Release: 14.caihong%{?dist}
Summary: Optional USB ADB device-mode runtime
License: Apache-2.0 AND BSD-3-Clause AND MIT
URL: https://github.com/Osilvfe/caihong-linux-rootfs
Source0: https://github.com/FairyBand/caihong-linux-rootfs/archive/%{rootfs_commit}.tar.gz
Source1: https://deb.debian.org/debian/pool/main/a/android-platform-tools/adbd_34.0.5-13_arm64.deb
Source2: https://deb.debian.org/debian/pool/main/a/android-platform-tools/android-libbase_34.0.5-13_arm64.deb
Source3: https://deb.debian.org/debian/pool/main/a/android-platform-tools/android-libcutils_34.0.5-13_arm64.deb
Source4: https://deb.debian.org/debian/pool/main/a/android-platform-tools/android-liblog_34.0.5-13_arm64.deb
Source5: https://deb.debian.org/debian/pool/main/a/android-platform-external-boringssl/android-libboringssl_14.0.0+r45-3+b2_arm64.deb
Source6: https://deb.debian.org/debian/pool/main/p/protobuf/libprotobuf32t64_3.21.12-11+deb13u1_arm64.deb
ExclusiveArch: aarch64
BuildRequires: bsdtar
BuildRequires: tar
BuildRequires: xz
BuildRequires: curl
Requires: caihong-device-support

%description
Pinned Debian Android ADB device daemon and private runtime libraries. The
USB gadget service is disabled and additionally requires an opt-in marker.

%prep
%setup -q -n caihong-linux-rootfs-%{rootfs_commit}
%build
%install
mkdir -p %{buildroot}
CAIHONG_ADBD_CACHE=%{_sourcedir} scripts/install-caihong-adbd.sh %{buildroot}
%check
test -x %{buildroot}/usr/bin/adbd
LD_LIBRARY_PATH=%{buildroot}/usr/lib/caihong-adbd ldd %{buildroot}/usr/bin/adbd > adbd-ldd
! grep -q 'not found' adbd-ldd
%files
%{_bindir}/adbd
%{_prefix}/lib/caihong-adbd/
%license %{_datadir}/licenses/caihong-adbd/
