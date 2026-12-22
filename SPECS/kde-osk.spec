Name:           kde-osk
Version:        0.1.0
Release:        1%{?dist}
Summary:        Fcitx5-compatible Plasma on-screen keyboard preview
License:        MIT
URL:            https://github.com/FairyBand/KDE_osk
%global commit 1406fe867bfa520a24a1d471d2382c1cc8e0dc89
Source0:        https://github.com/FairyBand/KDE_osk/archive/%{commit}.tar.gz

BuildRequires:  cmake
BuildRequires:  ninja-build
BuildRequires:  gcc-c++
BuildRequires:  pkgconfig(libudev)
BuildRequires:  pkgconfig(xkbcommon)
BuildRequires:  cmake(Qt6Core)
BuildRequires:  cmake(Qt6Gui)
BuildRequires:  cmake(Qt6Qml)
BuildRequires:  cmake(Qt6Quick)
BuildRequires:  cmake(Qt6QuickControls2)
BuildRequires:  cmake(Qt6DBus)
BuildRequires:  cmake(Qt6Test)
BuildRequires:  cmake(LayerShellQt)
BuildRequires:  cmake(Fcitx5Core)
BuildRequires:  cmake(Fcitx5Utils)
BuildRequires:  dbus-daemon
BuildRequires:  glib2
Requires:       fcitx5

%description
Preview on-screen keyboard for ordinary Plasma Wayland sessions using
Fcitx5, without replacing the compositor's input-method client.

%prep
%autosetup -n KDE_osk-%{commit}
%build
%cmake -G Ninja -DBUILD_TESTING=ON \
  -DKDE_OSK_BUILD_FCITX5_BRIDGE=ON \
  -DKDE_OSK_BUILD_KWIN_BROKER=OFF \
  -DKDE_OSK_BUILD_INPUT_PANEL=OFF \
  -DKDE_OSK_BUILD_SDDM_INPUTMETHOD=OFF \
  -DKDE_OSK_USE_LAYER_SHELL=ON \
  -DKDE_OSK_SYSTEMD_USER_UNIT_DIR=%{_prefix}/lib/systemd/user
%cmake_build
%install
%cmake_install
%check
%ctest
tests/smoke-shell.sh %{_vpath_builddir}/kde-osk-shell
%files
%license LICENSE
%{_bindir}/kde-osk-shell
%{_libdir}/fcitx5/libfcitx5-kde-osk-bridge.so
%{_datadir}/fcitx5/addon/fcitx5-kde-osk-bridge.conf
%{_datadir}/applications/kde-osk-shell.desktop
%{_datadir}/dbus-1/services/org.kde.KdeOsk.service
%{_datadir}/dbus-1/interfaces/org.kde.KdeOsk.Keyboard.xml
%{_prefix}/lib/systemd/user/kde-osk-shell.service
%{_datadir}/kde-osk/
%{_docdir}/KdeOsk/

