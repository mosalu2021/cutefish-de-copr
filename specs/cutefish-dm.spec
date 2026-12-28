%global commit 36abaf4a7e44430b0c3306330d7f80baa55bc052
%global shortcommit %(c=%{commit}; echo ${c:0:8})
%global snapdate 20261202

Name:           cutefish-dm
Version:        1.0
Release:        0.5.%{snapdate}git%{shortcommit}%{?dist}
Summary:        Cutefish login manager
License:        BSD-3-Clause
URL:            https://github.com/cutefishos/cutefish-dm
Source0:        %{url}/archive/%{commit}/cutefish-dm-%{commit}.tar.gz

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
BuildRequires:  cutefish-toolkit-devel
BuildRequires:  cutefish-framework-devel
BuildRequires:  pam-devel
BuildRequires:  checkpolicy
BuildRequires:  policycoreutils
Requires:       cutefish-toolkit
Requires:       cutefish-framework
Requires:       cutefish-core
Requires:       pam
Requires:       policycoreutils
Requires(pre):  shadow-utils
Provides:       user(cutefish-greeter)
Provides:       group(cutefish-greeter)

%description
Cutefish login manager.
Built from the cutefishos/cutefish-dm repository (snapshot of commit %{shortcommit}).

%prep
%autosetup -n cutefish-dm-%{commit}
# Debian common-* PAM includes -> Fedora system-auth; /etc/default/locale -> /etc/locale.conf
sed -i -e 's|^@include common-auth|auth       substack     system-auth|' -e 's|^@include common-account|account    include      system-auth|' -e 's|^@include common-session|session    include      system-auth|' -e 's|^@include common-password|password   include      system-auth|' -e 's|envfile=/etc/default/locale|envfile=/etc/locale.conf|' data/cutefish-dm.pam data/cutefish-dm-greeter.pam
if grep -q common- data/cutefish-dm.pam data/cutefish-dm-greeter.pam; then echo 'PAM patch incomplete'; exit 1; fi

%build
%cmake -G Ninja -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=OFF
%cmake_build

# SELinux: let cutefish-dm-helper start the greeter and the user session (process transition)
cat > cutefish_dm.te <<'EOF'
module cutefish_dm 1.0;

require {
    type unconfined_service_t;
    type unconfined_t;
    class process transition;
}

allow unconfined_service_t unconfined_t:process transition;
EOF
checkmodule -M -m -o cutefish_dm.mod cutefish_dm.te
semodule_package -o cutefish_dm.pp -m cutefish_dm.mod

%install
%cmake_install
install -Dm644 cutefish_dm.pp %{buildroot}%{_datadir}/selinux/packages/cutefish_dm.pp
install -d -m 0700 %{buildroot}%{_sharedstatedir}/cutefish-greeter
cat > cutefish-dm-enable <<'HELPEREOF'
#!/bin/sh
# cutefish-dm-enable on|off|status [--quiet]
# Makes cutefish-dm the display manager, or restores the one that was active before.
LINK=/etc/systemd/system/display-manager.service
STATE=/var/lib/cutefish-dm/previous-dm
UNITDIR=/usr/lib/systemd/system
CF=cutefish-dm.service
QUIET=0
for a in "$@"; do [ "$a" = "--quiet" ] && QUIET=1; done
say() { [ "$QUIET" = 1 ] || echo "$*"; }
run() { if [ "$QUIET" = 1 ]; then "$@" >/dev/null 2>&1; else "$@"; fi; }
current() { t=$(readlink -f "$LINK" 2>/dev/null) && [ -e "$t" ] && basename "$t"; }

if [ "$(id -u)" != 0 ] && [ "$1" != "status" ]; then
    echo "Run as root: sudo cutefish-dm-enable on|off|status"; exit 1
fi

case "$1" in
on)
    [ -e "$UNITDIR/$CF" ] || { echo "cutefish-dm is not installed"; exit 1; }
    cur=$(current)
    if [ -n "$cur" ] && [ "$cur" != "$CF" ]; then
        mkdir -p "$(dirname "$STATE")"
        echo "$cur" > "$STATE"
        say "Previous display manager: $cur (saved)"
        run systemctl disable "$cur"
    fi
    run systemctl enable --force "$CF" || exit 1
    say "cutefish-dm is now the display manager (takes effect at the next boot)."
    ;;
off)
    cur=$(current)
    if [ "$cur" != "$CF" ]; then
        run systemctl disable "$CF"
        say "cutefish-dm was not the active display manager; nothing else changed."
        exit 0
    fi
    prev=$(cat "$STATE" 2>/dev/null)
    if [ -z "$prev" ] || [ ! -e "$UNITDIR/$prev" ]; then
        prev=
        for c in sddm gdm lightdm; do
            [ -e "$UNITDIR/$c.service" ] && { prev="$c.service"; break; }
        done
    fi
    run systemctl disable "$CF"
    if [ -n "$prev" ]; then
        run systemctl enable --force "$prev"
        say "Restored $prev as the display manager (takes effect at the next boot)."
    else
        say "WARNING: no other display manager is installed; the system will boot to a text console."
    fi
    rm -f "$STATE"
    ;;
status)
    echo "display manager: $(current || echo none)"
    echo "cutefish-dm:     $(systemctl is-enabled "$CF" 2>&1)"
    [ -f "$STATE" ] && echo "previous:        $(cat "$STATE")"
    ;;
*)
    echo "usage: cutefish-dm-enable on|off|status [--quiet]"; exit 1 ;;
esac
HELPEREOF
install -Dm755 cutefish-dm-enable %{buildroot}%{_bindir}/cutefish-dm-enable
find %{buildroot} \( -type f -o -type l \) -printf '/%%P\n' | sort > files.list
cp files.list main.list

%pre
getent group cutefish-greeter >/dev/null || groupadd -r cutefish-greeter
getent passwd cutefish-greeter >/dev/null || useradd -r -g cutefish-greeter -d /var/lib/cutefish-greeter -M -s /sbin/nologin cutefish-greeter

%post
%systemd_post cutefish-dm.service
semodule -n -i %{_datadir}/selinux/packages/cutefish_dm.pp >/dev/null 2>&1 || :
if selinuxenabled; then load_policy || :; fi

%preun
if [ $1 -eq 0 ] && [ -x %{_bindir}/cutefish-dm-enable ]; then
    %{_bindir}/cutefish-dm-enable off --quiet || :
fi
%systemd_preun cutefish-dm.service

%postun
if [ $1 -eq 0 ]; then
    semodule -n -r cutefish_dm >/dev/null 2>&1 || :
    if selinuxenabled; then load_policy || :; fi
fi

%files -f main.list
%license LICENSE
%attr(0700,cutefish-greeter,cutefish-greeter) %dir /var/lib/cutefish-greeter

%changelog
* Wed Dec 02 2026 Packager <packager@example.com> - 1.0-0.1.%{snapdate}git%{shortcommit}
- Initial COPR snapshot of %{commit}
