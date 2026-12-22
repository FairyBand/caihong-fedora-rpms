%{!?rootfs_commit:%global rootfs_commit b931494f3d2190dc007bd9e92a1a4556570e6261}
%global rootfs_name caihong-linux-rootfs-%{rootfs_commit}
%global libssc_commit 0cf77b93b55752da34dca2dcecc06fca8665184b
%global libssc_version 0.4.4
%global proxy_version 3.9
%global debug_package %{nil}
# Keep private library dependencies scoped to this RPM.
%global __provides_exclude_from ^%{_libdir}/caihong-ssc/.*$
%global __requires_exclude ^lib(ssc[.]so[.]2|hexagonrpc[.]so[.]0[.]5).*$
Name:           caihong-ssc
Version:        0.1.0
Release:        106.caihong%{?dist}
Summary:        Caihong Qualcomm Sensor Subsystem userspace (source-built)
License:        GPL-2.0-only AND GPL-3.0-only AND GPL-3.0-or-later AND LicenseRef-Caihong-Stock-Firmware
URL:            https://github.com/Osilvfe/caihong-linux-rootfs
Source0:        https://github.com/FairyBand/caihong-linux-rootfs/archive/%{rootfs_commit}.tar.gz
# Debian's verbatim original archive is git-archive of libssc_commit.
# This mirror avoids the unreliable Codeberg archive endpoint.
Source1:        https://deb.debian.org/debian/pool/main/libs/libssc/libssc_%{libssc_version}.orig.tar.gz
Source2:        https://deb.debian.org/debian/pool/main/i/iio-sensor-proxy/iio-sensor-proxy_%{proxy_version}.orig.tar.bz2
ExclusiveArch:  aarch64
BuildRequires:  gcc
BuildRequires:  git-core
BuildRequires:  meson
BuildRequires:  ninja-build
BuildRequires:  patch
BuildRequires:  binutils
BuildRequires:  file
BuildRequires:  systemd-rpm-macros
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(gio-unix-2.0)
BuildRequires:  pkgconfig(qmi-glib)
BuildRequires:  pkgconfig(libprotobuf-c)
BuildRequires:  pkgconfig(gudev-1.0)
BuildRequires:  pkgconfig(polkit-gobject-1)
BuildRequires:  protobuf-compiler
BuildRequires:  protobuf-c-compiler
BuildRequires:  python3-devel
BuildRequires:  glib2-devel
BuildRequires:  libxml2
Requires:       iio-sensor-proxy
Requires:       systemd
%description
Board-specific Qualcomm Sensor Subsystem listener and SensorProxy backend for
the OnePlus Pad Pro Caihong. Builds patched libssc and iio-sensor-proxy from
pinned source, preserving the stock sensor seed and validated hexagonrpc
runtime. Does not replace the distribution iio-sensor-proxy package.

%prep
%setup -q -n %{rootfs_name}
printf '%s  %s\n' 716d6bd6b34d2d753060c6b54c9a87e34fae75b724c763bf9ef487efa3621587 %{SOURCE1} | sha256sum -c -
printf '%s  %s\n' 19a4ae99b1b8af603fc789841025f9747bf445418d69ec7389e75adb6c8186bf %{SOURCE2} | sha256sum -c -
# The pinned mirror tar's PAX comment identifies the exact upstream commit.
gzip -dc %{SOURCE1} > libssc.tar
test "$(git get-tar-commit-id < libssc.tar)" = "%{libssc_commit}"
tar -xf libssc.tar
rm libssc.tar
tar -xf %{SOURCE2}
test "$(git hash-object libssc/src/libssc-sensor.c)" = 2cf686fe2a493a468bdf6a000ed508fbcf7a89df
patch -d libssc -Np1 --batch -i "$PWD/packaging/libssc/0001-per-operation-report-handler.patch"
for p in packaging/iio-sensor-proxy/*.patch; do
    patch -d iio-sensor-proxy-%{proxy_version} -Np1 --batch -i "$PWD/$p"
done
(cd firmware-assets/caihong-ssc && sha256sum -c SHA256SUMS)

%build
%set_build_flags
meson setup libssc-build libssc --buildtype=release --prefix=%{_prefix} --libdir=%{_lib}
ninja -C libssc-build src/libssc.so.2
PKG_CONFIG_PATH="$PWD/libssc-build/meson-uninstalled" meson setup proxy-build iio-sensor-proxy-%{proxy_version} \
    --buildtype=release --prefix=%{_prefix} --libdir=%{_lib} --libexecdir=%{_libexecdir} \
    -Dssc-support=enabled -Dudevrulesdir=%{_udevrulesdir} -Dsystemdsystemunitdir=%{_unitdir}
meson compile -C proxy-build

%install
install -Dpm 0755 firmware-assets/caihong-ssc/bin/hexagonrpcd \
    %{buildroot}%{_libexecdir}/caihong-ssc/hexagonrpcd
install -Dpm 0755 firmware-assets/caihong-ssc/lib/libhexagonrpc.so.0.5 \
    %{buildroot}%{_libdir}/caihong-ssc/libhexagonrpc.so.0.5
install -Dpm 0755 libssc-build/src/libssc.so.2 \
    %{buildroot}%{_libdir}/caihong-ssc/libssc.so.2
# Meson links against an uninstalled private library during build. Remove
# build paths from installed proxy; the service supplies private LD_LIBRARY_PATH.
# Install the proxy through Meson first, which strips build-tree RPATH.
DESTDIR="$PWD/proxy-stage" meson install -C proxy-build --no-rebuild
install -Dpm 0755 proxy-stage%{_libexecdir}/iio-sensor-proxy \
    %{buildroot}%{_libexecdir}/caihong-ssc/iio-sensor-proxy
install -Dpm 0644 scripts/ssc/caihong-ssc.service \
    %{buildroot}%{_unitdir}/caihong-ssc.service
install -Dpm 0644 scripts/ssc/90-caihong-ssc.rules \
    %{buildroot}%{_udevrulesdir}/90-caihong-ssc.rules
install -Dpm 0644 scripts/ssc/iio-sensor-proxy.conf \
    %{buildroot}%{_unitdir}/iio-sensor-proxy.service.d/caihong-ssc.conf
sed -i \
    -e 's#/usr/local/libexec/caihong-ssc#%{_libexecdir}/caihong-ssc#g' \
    -e 's#/usr/local/lib/caihong-ssc#%{_libdir}/caihong-ssc#g' \
    %{buildroot}%{_unitdir}/caihong-ssc.service \
    %{buildroot}%{_unitdir}/iio-sensor-proxy.service.d/caihong-ssc.conf
install -dpm 0755 %{buildroot}%{_sharedstatedir}/caihong-ssc/root
cp -a --no-preserve=ownership firmware-assets/caihong-ssc/root/. \
    %{buildroot}%{_sharedstatedir}/caihong-ssc/root/
# Registry files are mutable calibration state. RPM must retain locally changed
# files during an update and must not reset a running device's calibration.
(cd %{buildroot} && find .%{_sharedstatedir}/caihong-ssc/root -type d -print | sed 's#^\.#%%dir #'; \
 find .%{_sharedstatedir}/caihong-ssc/root ! -type d -print | sed 's#^\.#%%config(noreplace) #') > ssc-state.files
install -dpm 0755 %{buildroot}%{_datadir}/caihong
cat > %{buildroot}%{_datadir}/caihong/ssc-build-info <<INFO
libssc_version=%{libssc_version}
source_commit=%{libssc_commit}
patch_sha256=$(sha256sum packaging/libssc/0001-per-operation-report-handler.patch | cut -d ' ' -f 1)
concurrent_open=per-operation-handler
iio_sensor_proxy_version=%{proxy_version}
iio_sensor_proxy_sha256=19a4ae99b1b8af603fc789841025f9747bf445418d69ec7389e75adb6c8186bf
INFO
cp libssc/LICENSE LICENSE.libssc
cp iio-sensor-proxy-%{proxy_version}/COPYING LICENSE.iio-sensor-proxy
cp firmware-assets/caihong-ssc/SOURCE.md SOURCE.ssc.md

%check
bash packaging/libssc/run-regression.sh "$PWD/libssc" "$PWD/libssc-build" "$PWD/packaging/libssc/test-concurrent-open.c"
meson test -C proxy-build --print-errorlogs
for f in %{buildroot}%{_libexecdir}/caihong-ssc/* %{buildroot}%{_libdir}/caihong-ssc/*.so.*; do
    LC_ALL=C readelf -h "$f" | grep -Eq 'Machine: +AArch64'
done
# Guard against leaking absolute build paths into the packaged executable.
! readelf -d %{buildroot}%{_libexecdir}/caihong-ssc/iio-sensor-proxy | grep -E 'RPATH|RUNPATH'
readelf -d %{buildroot}%{_libexecdir}/caihong-ssc/iio-sensor-proxy | grep 'libssc.so.2'
test -s %{buildroot}%{_datadir}/caihong/ssc-build-info

%post
%systemd_post caihong-ssc.service
udevadm control --reload-rules >/dev/null 2>&1 || :

%preun
%systemd_preun caihong-ssc.service

%postun
%systemd_postun_with_restart caihong-ssc.service
udevadm control --reload-rules >/dev/null 2>&1 || :

%files -f ssc-state.files
%license LICENSE LICENSE.libssc LICENSE.iio-sensor-proxy
%doc SOURCE.ssc.md
%dir %{_libexecdir}/caihong-ssc
%{_libexecdir}/caihong-ssc/hexagonrpcd
%{_libexecdir}/caihong-ssc/iio-sensor-proxy
%dir %{_libdir}/caihong-ssc
%{_libdir}/caihong-ssc/libhexagonrpc.so.0.5
%{_libdir}/caihong-ssc/libssc.so.2
%{_unitdir}/caihong-ssc.service
%{_unitdir}/iio-sensor-proxy.service.d/caihong-ssc.conf
%{_udevrulesdir}/90-caihong-ssc.rules
%dir %{_sharedstatedir}/caihong-ssc
%{_datadir}/caihong/ssc-build-info
