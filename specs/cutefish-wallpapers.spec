%global commit d0e37fb7e9a6498b0d5f31c51a7df3facbae15c9
%global shortcommit %(c=%{commit}; echo ${c:0:8})
%global snapdate 20261202
%global debug_package %{nil}

Name:           cutefish-wallpapers
Version:        1.0
Release:        0.1.%{snapdate}git%{shortcommit}%{?dist}
Summary:        Default Cutefish wallpapers
License:        LicenseRef-Unsplash
URL:            https://github.com/cutefishos/wallpapers
Source0:        %{url}/archive/%{commit}/wallpapers-%{commit}.tar.gz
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

%description
Default Cutefish wallpapers.
Built from the cutefishos/wallpapers repository (snapshot of commit %{shortcommit}).

%prep
%autosetup -n wallpapers-%{commit}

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
