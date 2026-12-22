%{!?rootfs_commit:%global rootfs_commit b931494f3d2190dc007bd9e92a1a4556570e6261}
%global rootfs_name caihong-linux-rootfs-%{rootfs_commit}
# The bundle contains Hexagon v75 DSP ELFs as well as ARM64 GNU/Linux ELFs.
# Do not run host stripping/relinking on the DSP or Qualcomm-provided files.
%global __os_install_post %{nil}
%global debug_package %{nil}
%global _build_id_links none
Name:           caihong-npu
Version:        2.45.0
Release:        1.caihong%{?dist}
Summary:        Caihong CDSP FastRPC and QAIRT HTP NPU runtime
License:        GPL-2.0-only AND BSD-3-Clause AND LicenseRef-Qualcomm-QAIRT-EULA AND LicenseRef-Caihong-Stock-Firmware
URL:            https://github.com/Osilvfe/caihong-linux-rootfs
Source0:        https://github.com/FairyBand/caihong-linux-rootfs/archive/%{rootfs_commit}.tar.gz
ExclusiveArch:  aarch64
# Hexagon DSP libraries must not generate AArch64 requirements/provides.
# Explicit host dependencies are based on the ELF NEEDED entries in the
# upstream payload. Qualcomm proprietary files retain upstream notices.
AutoReqProv:    no
BuildRequires:  gcc
BuildRequires:  binutils
BuildRequires:  file
BuildRequires:  systemd-rpm-macros
Requires:       glibc >= 2.38
Requires:       libgcc
Requires:       libstdc++
Requires:       libyaml
Requires:       libbsd
Requires:       libmd
Requires:       systemd-udev
%description
Qualcomm CDSP FastRPC and QAIRT/QNN HTP v75 test/runtime bundle already delivered
by upstream Caihong. Linux ARM64 runtime and Hexagon DSP payload keep their
distinct upstream licenses. See SOURCE.md and THIRD_PARTY_NOTICES.QAIRT.md.
This does not grant additional redistribution rights.

%prep
%setup -q -n %{rootfs_name}
(cd firmware-assets/caihong-npu && sha256sum -c SHA256SUMS)
# Resolve the test helper paths to Fedora's libexec directory.
sed -i 's#/usr/local/libexec/caihong-npu-htp#%{_libexecdir}/caihong-npu-htp#g' tools/caihong-npu-info.c

%build
%set_build_flags
%{__cc} $CFLAGS $LDFLAGS -Wall -Wextra -Werror -o caihong-npu-info tools/caihong-npu-info.c -ldl

%install
mkdir -p %{buildroot}
bash scripts/install-caihong-npu.sh firmware-assets/caihong-npu %{buildroot} %{_lib}
install -d %{buildroot}%{_libexecdir}
mv %{buildroot}/usr/local/libexec/caihong-npu-htp-self-test %{buildroot}%{_libexecdir}/
mv %{buildroot}/usr/local/libexec/caihong-npu-htp-conv-test %{buildroot}%{_libexecdir}/
install -Dpm 0755 caihong-npu-info %{buildroot}%{_sbindir}/caihong-npu-info

%check
for f in %{buildroot}%{_sbindir}/caihong-npu-info %{buildroot}%{_libexecdir}/caihong-npu-htp-* \
         %{buildroot}%{_libdir}/libcdsprpc.so.1.0.0 \
         %{buildroot}%{_libdir}/caihong-npu/libcalculator.so \
         %{buildroot}%{_libdir}/caihong-npu/qnn/*.so; do
    LC_ALL=C readelf -h "$f" | grep -Eq 'Machine: +AArch64'
done
for f in %{buildroot}%{_datadir}/caihong-npu/dsp/v75/*; do
    file "$f" | grep -q 'QUALCOMM DSP6'
done
for f in %{buildroot}/usr/lib/dsp/*; do test -e "$f"; done
test "$(readlink %{buildroot}%{_libdir}/libcdsprpc.so.1)" = libcdsprpc.so.1.0.0
test -s %{buildroot}%{_datadir}/licenses/caihong-npu/THIRD_PARTY_NOTICES.QAIRT.md

%files
%license LICENSE
%license %{_datadir}/licenses/caihong-npu
%doc %{_datadir}/doc/caihong-npu
%{_sbindir}/caihong-npu-info
%{_libexecdir}/caihong-npu-htp-self-test
%{_libexecdir}/caihong-npu-htp-conv-test
%{_libdir}/libcdsprpc.so*
%{_libdir}/libQnnHtp.so
%{_libdir}/libQnnHtpPrepare.so
%{_libdir}/libQnnHtpV75Stub.so
%{_libdir}/caihong-npu
%{_datadir}/caihong-npu
%dir /usr/lib/dsp
/usr/lib/dsp/fastrpc_shell_unsigned_3
/usr/lib/dsp/libcalculator_skel.so
/usr/lib/dsp/libQnnHtpV75Skel.so
/usr/lib/dsp/libc++.so.1
/usr/lib/dsp/libc++abi.so.1
%{_udevrulesdir}/99-caihong-fastrpc.rules
