Name:           cutefish-desktop-dm
Version:        1.0
Release:        0.1%{?dist}
Summary:        Use the Cutefish login manager (cutefish-dm) as the default login screen
License:        BSD-3-Clause
BuildArch:      noarch
Requires:       cutefish-desktop
Requires:       cutefish-dm
Requires(post): cutefish-dm
Requires(preun): cutefish-dm

%description
Installing this package makes cutefish-dm the display manager and remembers the previous one
(for example SDDM or GDM). Removing the package restores it. The same switch is available at any time with
'sudo cutefish-dm-enable on|off|status'.

%post
if [ $1 -eq 1 ] && [ -x %{_bindir}/cutefish-dm-enable ]; then
    %{_bindir}/cutefish-dm-enable on --quiet || :
fi

%preun
if [ $1 -eq 0 ] && [ -x %{_bindir}/cutefish-dm-enable ]; then
    %{_bindir}/cutefish-dm-enable off --quiet || :
fi

%files

%changelog
* Sat Dec 05 2026 Packager <packager@example.com> - 1.0-0.1
- Optional package that makes cutefish-dm the default login screen
