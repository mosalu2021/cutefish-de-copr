%global commit 785bf14844d4e9e7b816f6a8bd29949a0b3b3e7b
%global shortcommit %(c=%{commit}; echo ${c:0:8})
%global snapdate 20261202
%global debug_package %{nil}

Name:           cutefish-computer-use
Version:        1.0
Release:        0.1.%{snapdate}git%{shortcommit}%{?dist}
Summary:        MCP server that lets agents see and use the Cutefish desktop
License:        BSD-3-Clause
URL:            https://github.com/cutefishos/cutefish-computer-use
Source0:        %{url}/archive/%{commit}/cutefish-computer-use-%{commit}.tar.gz

BuildRequires:  cargo
BuildRequires:  rust
BuildRequires:  pkgconfig(wayland-client)
BuildRequires:  git

%description
MCP server that lets agents such as Claude Code and Codex see and use the Cutefish desktop, with the user's permission.

%prep
%autosetup -n cutefish-computer-use-%{commit}
# upstream's .cargo/config.toml builds offline against Debian crates; use crates.io (needs COPR enable_net)
rm -rf .cargo

%build
cargo build --release

%install
install -Dm755 target/release/cutefish-computer-use %{buildroot}%{_bindir}/cutefish-computer-use

%files
%license LICENSE
%{_bindir}/cutefish-computer-use

%changelog
* Wed Dec 02 2026 Packager <packager@example.com> - 1.0-0.1.%{snapdate}git%{shortcommit}
- Initial COPR snapshot
