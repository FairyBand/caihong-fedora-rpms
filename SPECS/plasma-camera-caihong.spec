%global commit 45c187e328793c05e15694aa5a3f653653c300f4

Name:           plasma-camera
# Fedora 45 already ships 26.08.2; the epoch keeps our patched 26.08.1
# installed on upgrade rather than silently reverting to the stock app.
Epoch:          1
Version:        26.08.1
Release:        1.caihong%{?dist}
Summary:        Plasma Camera with direct Caihong hardware ISP support
License:        BSD-3-Clause AND GPL-2.0-or-later AND CC0-1.0 AND GPL-3.0-or-later
URL:            https://github.com/Osilvfe/plasma-camera/tree/caihong-camera
Source0:        https://github.com/Osilvfe/plasma-camera/archive/%{commit}/plasma-camera-%{commit}.tar.gz

BuildRequires:  cmake
BuildRequires:  ninja-build
BuildRequires:  gcc-c++
BuildRequires:  extra-cmake-modules
BuildRequires:  gettext
BuildRequires:  desktop-file-utils
BuildRequires:  cmake(Qt6Core) >= 6.8
BuildRequires:  cmake(Qt6Gui)
BuildRequires:  cmake(Qt6Qml)
BuildRequires:  cmake(Qt6Quick)
BuildRequires:  cmake(Qt6QuickControls2)
BuildRequires:  cmake(Qt6Test)
BuildRequires:  cmake(Qt6Widgets)
BuildRequires:  cmake(Qt6Svg)
BuildRequires:  cmake(Qt6Sensors)
BuildRequires:  cmake(Qt6Multimedia) >= 6.8
BuildRequires:  cmake(KF6Kirigami)
BuildRequires:  cmake(KF6CoreAddons)
BuildRequires:  cmake(KF6I18n)
BuildRequires:  cmake(KF6Config)
BuildRequires:  exiv2-devel
BuildRequires:  pkgconf-pkg-config
BuildRequires:  pkgconfig(libcamera) >= 0.7.2
# Require the Caihong provider, not merely the stock libcamera SONAME.
BuildRequires:  libcamera-caihong >= 1:0.7.2-104.caihong
BuildRequires:  libcamera-devel >= 1:0.7.2-104.caihong
Requires:       libcamera-caihong >= 1:0.7.2-104.caihong
Requires:       kf6-kirigami
Requires:       kf6-kirigami-addons
Requires:       qt6-qtdeclarative
Requires:       qt6-qtmultimedia
Requires:       qt6-qtwayland
Requires:       breeze-icon-theme
Provides:       plasma-camera-caihong = %{epoch}:%{version}-%{release}

%description
Plasma Camera from the Caihong camera branch, using libcamera directly for
front and rear camera access through the hardware Camera ICP/BPS image
signal processor. Qt Multimedia handles recording. Unlike camera portal
clients, this application does not require WirePlumber's libcamera monitor.

%prep
%autosetup -n plasma-camera-%{commit}

%build
%cmake -G Ninja -DBUILD_TESTING=OFF
%cmake_build

%install
%cmake_install
%find_lang plasma-camera
install -dpm 0755 %{buildroot}%{_datadir}/caihong
cat > %{buildroot}%{_datadir}/caihong/plasma-camera-build-info << BUILDINFO
build=caihong
version=%{version}
source_commit=%{commit}
backend=libcamera-direct
autofocus=single-trigger
white_balance=presets
noise_reduction=selectable
sharpness=selectable
flash=off-single-torch
flash_torch_intensity=200000
flash_capture_intensity=500000
video_frame_rate=libcamera-frame-duration
photo_quality=jpeg-95
BUILDINFO
chmod 0644 %{buildroot}%{_datadir}/caihong/plasma-camera-build-info

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/org.kde.plasma.camera.desktop
# This checks ABI linkage and catches unresolved symbols without opening a
# real camera. Device ISP, audio and interactive preview need a Caihong.
ldd -r %{buildroot}%{_bindir}/plasma-camera | tee %{_vpath_builddir}/camera-linkage.txt
! grep -E 'not found|undefined symbol' %{_vpath_builddir}/camera-linkage.txt
grep -F 'libcamera.so.0.7' %{_vpath_builddir}/camera-linkage.txt

%files -f plasma-camera.lang
%license LICENSES/*.txt
%doc README.md
%{_bindir}/plasma-camera
%{_datadir}/applications/org.kde.plasma.camera.desktop
%{_metainfodir}/org.kde.plasma.camera.appdata.xml
%{_datadir}/caihong/plasma-camera-build-info

%changelog
* Tue Dec 22 2026 Caihong Maintainers <caihong@example.invalid> - 1:26.08.1-1.caihong
- Package upstream Caihong direct libcamera application from 45c187e32879.
