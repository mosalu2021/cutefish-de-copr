Name:           cutefish-desktop
Version:        1.0
Release:        0.1%{?dist}
Summary:        Cutefish desktop (metapackage)
License:        BSD-3-Clause
BuildArch:      noarch
Requires:       cutefish-toolkit
Requires:       cutefish-framework
Requires:       cutefish-core
Requires:       cutefish-compositor
Requires:       cutefish-filemanager
Requires:       cutefish-icons
Requires:       cutefish-wallpapers
Requires:       cutefish-settings
Requires:       cutefish-terminal
Requires:       xdg-desktop-portal-cutefish
Requires:       cutefish-qt-plugins
Requires:       cutefish-text-editor
Requires:       cutefish-video-player
Requires:       cutefish-calendar
Requires:       cutefish-calculator
Requires:       cutefish-clock
Requires:       cutefish-disk-utility
Requires:       cutefish-preview
Requires:       cutefish-system-monitor
Recommends:     systemd-coredump

%description
Installs the Cutefish desktop. Optional extras not pulled in: cutefish-dm (login screen), cutefish-computer-use.

%files

%changelog
* Wed Dec 02 2026 Packager <packager@example.com> - 1.0-0.1
- Initial metapackage
