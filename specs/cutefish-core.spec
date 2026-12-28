%global commit 77e849021064a511b96d846bfedd5c57e2c4bddb
%global shortcommit %(c=%{commit}; echo ${c:0:8})
%global snapdate 20261202

Name:           cutefish-core
Version:        1.0
Release:        0.3.%{snapdate}git%{shortcommit}%{?dist}
Summary:        Cutefish session, system services, polkit agent and screen recorder
License:        BSD-3-Clause
URL:            https://github.com/cutefishos/cutefish-core
Source0:        %{url}/archive/%{commit}/cutefish-core-%{commit}.tar.gz

BuildRequires:  perl-interpreter
BuildRequires:  gcc-c++
BuildRequires:  cmake
BuildRequires:  ninja-build
BuildRequires:  pkgconfig
BuildRequires:  git
BuildRequires:  python3
BuildRequires:  gettext
BuildRequires:  clang
BuildRequires:  curl
BuildRequires:  gtk-update-icon-cache
BuildRequires:  systemd-rpm-macros
BuildRequires:  /usr/bin/dbus-run-session
BuildRequires:  pkgconfig(wayland-client)
BuildRequires:  pkgconfig(wayland-server)
BuildRequires:  pkgconfig(wayland-egl)
BuildRequires:  pkgconfig(wayland-scanner)
BuildRequires:  pkgconfig(wayland-protocols) >= 1.39
BuildRequires:  pkgconfig(egl)
BuildRequires:  pkgconfig(glesv2)
BuildRequires:  pkgconfig(xkbcommon)
BuildRequires:  pkgconfig(libsystemd)
BuildRequires:  pkgconfig(fontconfig)
BuildRequires:  pkgconfig(freetype2)
BuildRequires:  pkgconfig(harfbuzz)
BuildRequires:  pkgconfig(icu-uc)
BuildRequires:  pkgconfig(icu-i18n)
BuildRequires:  pkgconfig(expat)
BuildRequires:  pkgconfig(libpng)
BuildRequires:  pkgconfig(libjpeg)
BuildRequires:  pkgconfig(zlib)
BuildRequires:  pkgconfig(libwebp)
BuildRequires:  pkgconfig(libtiff-4)
BuildRequires:  pkgconfig(libheif)
BuildRequires:  pkgconfig(libjxl)
BuildRequires:  pkgconfig(libjxl_threads)
BuildRequires:  pkgconfig(gbm)
BuildRequires:  pkgconfig(libdrm)
BuildRequires:  pkgconfig(libavcodec)
BuildRequires:  pkgconfig(libavformat)
BuildRequires:  pkgconfig(libavutil)
BuildRequires:  pkgconfig(libswscale)
BuildRequires:  pkgconfig(libva)
BuildRequires:  pkgconfig(libpipewire-0.3)
BuildRequires:  pkgconfig(libspa-0.2)
BuildRequires:  cutefish-toolkit-devel
BuildRequires:  cutefish-framework-devel
BuildRequires:  polkit-devel
BuildRequires:  pam-devel
Requires:       cutefish-toolkit
Requires:       cutefish-framework
Requires:       accountsservice
Requires:       polkit
Requires:       gsettings-desktop-schemas
Requires:       xdg-user-dirs
Requires:       NetworkManager
Requires:       bluez
Requires:       upower
Requires:       ppd-service
Requires:       udisks2
Requires:       pipewire
Requires:       pipewire-pulseaudio
Requires:       wireplumber
Requires:       gnome-keyring
Requires:       xdg-desktop-portal
Requires:       xorg-x11-server-Xwayland
Requires:       adwaita-icon-theme
Requires:       glibc-common

%description
Cutefish session, system services, polkit agent and screen recorder.
Built from the cutefishos/cutefish-core repository (snapshot of commit %{shortcommit}).

%prep
%autosetup -n cutefish-core-%{commit}
# Debian -> Fedora path fixes
sed -i 's|/usr/lib/polkit-1/polkit-agent-helper-1|/usr/libexec/polkit-1/polkit-agent-helper-1|' polkit-agent/authsession.cpp
# graphical-session.target is never started by the Cutefish session, so xdg-desktop-portal (Requisite=) refuses to start
# and no file dialogs work. Start our own target, which BindsTo it (like plasma-workspace.target).
sed -i 's|^exec /usr/bin/cutefish-session|systemctl --user start --no-block cutefish-session.target >/dev/null 2>\&1 \|\| true\nexec /usr/bin/cutefish-session|' session/cutefish-wayland-session
grep -q 'cutefish-session.target' session/cutefish-wayland-session || { echo 'session script patch failed'; exit 1; }

%build
%cmake -G Ninja -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=OFF
%cmake_build

%install
%cmake_install
mkdir -p %{buildroot}%{_prefix}/lib/systemd/user
cat > %{buildroot}%{_prefix}/lib/systemd/user/cutefish-session.target <<'EOF'
[Unit]
Description=Cutefish session
Documentation=man:systemd.special(7)
BindsTo=graphical-session.target
Wants=graphical-session-pre.target
After=graphical-session-pre.target
EOF
find %{buildroot} \( -type f -o -type l \) -printf '/%%P\n' | sort > files.list
cp files.list main.list

%files -f main.list
%license LICENSE

%changelog
* Wed Dec 02 2026 Packager <packager@example.com> - 1.0-0.1.%{snapdate}git%{shortcommit}
- Initial COPR snapshot of %{commit}
