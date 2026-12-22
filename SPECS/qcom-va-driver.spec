%global commit 0980a1decf26d34c9aa71cd0a4a0d25703a7a17f
Name:           qcom-va-driver
Version:        1.1.1
Release:        1.caihong%{?dist}
Summary:        Qualcomm Iris VA-API video acceleration driver
License:        MIT
URL:            https://github.com/radxa-pkg/qcom-va-driver
Source0:        %{url}/archive/%{commit}/qcom-va-driver-%{commit}.tar.gz
ExclusiveArch:  aarch64
BuildRequires:  gcc-c++
BuildRequires:  gcc
BuildRequires:  meson
BuildRequires:  ninja-build
BuildRequires:  pkgconfig(libva) >= 1.10
BuildRequires:  pkgconfig(libdrm)
BuildRequires:  pkgconfig(egl)
BuildRequires:  pkgconfig(glesv2)
BuildRequires:  pkgconfig(gbm)

%description
VA-API backend for Qualcomm Iris hardware via the standard V4L2 stateful
kernel interface. H.264/HEVC decode and encode, VP9/AV1 decode when supported
by the hardware and firmware. No FFmpeg source patches or custom OBS plugin.
The driver uses the MSM DRM alias for normal libva selection.

%prep
%autosetup -n qcom-va-driver-%{commit}

%build
%meson -Dgpu_copy=enabled -Dcdsp_vpp=disabled -Dvulkan_vpp=disabled -Dtests=false -Dv4l2_symlink=false
%meson_build

%install
%meson_install
install -d %{buildroot}%{_prefix}/lib/environment.d %{buildroot}%{_datadir}/caihong
printf 'GST_VA_ALL_DRIVERS=1\n' > %{buildroot}%{_prefix}/lib/environment.d/95-caihong-vaapi.conf
printf 'source_commit=%s\nversion=%s\ngpu_copy=enabled\n' '%{commit}' '%{version}' > %{buildroot}%{_datadir}/caihong/vaapi-build-info

%check
%meson_test
test -s %{buildroot}%{_libdir}/dri/qcom_drv_video.so
test "$(readlink %{buildroot}%{_libdir}/dri/msm_drv_video.so)" = qcom_drv_video.so

%files
%{_libdir}/dri/qcom_drv_video.so
%{_libdir}/dri/msm_drv_video.so
%{_prefix}/lib/environment.d/95-caihong-vaapi.conf
%{_datadir}/caihong/vaapi-build-info
%doc %{_datadir}/doc/qcom-va-driver/README.md
%license %{_datadir}/licenses/qcom-va-driver/LICENSE
