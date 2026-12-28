%global commit 79e92537a2c67d7023db9fd9395b36f09de18218
%global shortcommit %(c=%{commit}; echo ${c:0:8})
%global snapdate 20261202
%global debug_package %{nil}

Name:           cutefish-icons
Version:        1.0
Release:        0.1.%{snapdate}git%{shortcommit}%{?dist}
Summary:        Default Cutefish icon theme
License:        GPL-3.0-or-later
URL:            https://github.com/cutefishos/icons
Source0:        %{url}/archive/%{commit}/icons-%{commit}.tar.gz
BuildArch:      noarch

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
Requires:       hicolor-icon-theme

%description
Default Cutefish icon theme.
Built from the cutefishos/icons repository (snapshot of commit %{shortcommit}).

%prep
%autosetup -n icons-%{commit}

%build
%cmake -G Ninja -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=OFF
%cmake_build

%install
%cmake_install
find %{buildroot} \( -type f -o -type l \) -printf '/%%P\n' | sort > files.list
cp files.list main.list

%files -f main.list
%license LICENSE

%changelog
* Wed Dec 02 2026 Packager <packager@example.com> - 1.0-0.1.%{snapdate}git%{shortcommit}
- Initial COPR snapshot of %{commit}
