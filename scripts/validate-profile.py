#!/usr/bin/env python3
"""Validate VIYALO's Artix buildiso profile shape and systemd-free package intent."""

from pathlib import Path
import re
import sys

try:
    import yaml
except ImportError:
    print("ERROR: PyYAML is required (Artix package: python-yaml).", file=sys.stderr)
    raise SystemExit(2)


ROOT = Path(__file__).resolve().parents[1]
COMMON_PATH = ROOT / "iso-profiles/common/common.yaml"
PROFILE_PATH = ROOT / "iso-profiles/viyalo/profile.yaml"
SDDM_CONFIG_PATH = ROOT / "iso-profiles/viyalo/live-overlay/etc/sddm.conf"
OVERLAY = ROOT / "iso-profiles/viyalo/root-overlay"
LIVE_OVERLAY = ROOT / "iso-profiles/viyalo/live-overlay"


def load_mapping(path: Path) -> dict:
    with path.open(encoding="utf-8") as stream:
        value = yaml.safe_load(stream)
    if not isinstance(value, dict):
        raise ValueError(f"{path.relative_to(ROOT)} must contain a YAML mapping")
    return value


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def walk_strings(value):
    if isinstance(value, dict):
        for key, child in value.items():
            yield from walk_strings(key)
            yield from walk_strings(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk_strings(child)
    elif isinstance(value, str):
        yield value


def main() -> int:
    try:
        common = load_mapping(COMMON_PATH)
        profile = load_mapping(PROFILE_PATH)
        require(isinstance(common.get("packages-base"), list), "common.yaml needs packages-base list")
        require(isinstance(common.get("packages-boot"), list), "common.yaml needs packages-boot list")
        require("iso-initcpio" in common["packages-boot"], "common.yaml must include iso-initcpio")
        boot_requirements = {"intel-ucode", "amd-ucode", "memtest86+"}
        require(
            boot_requirements <= set(common["packages-boot"]),
            "common.yaml packages-boot must include " + ", ".join(sorted(boot_requirements)),
        )
        require(
            "runit" in common.get("packages-init", {}),
            "common.yaml needs packages-init.runit for the selected init system",
        )
        require(isinstance(profile.get("live-session"), dict), "profile.yaml needs live-session mapping")
        require(bool(profile["live-session"].get("user")), "live-session.user is required")
        require(bool(profile["live-session"].get("password")), "live-session.password is required")
        require(
            isinstance(profile["live-session"].get("use-xlibre"), bool),
            "live-session.use-xlibre must be explicitly true or false",
        )
        require(
            isinstance(profile["live-session"].get("user-services"), list),
            "live-session.user-services list is required",
        )
        require(isinstance(profile.get("rootfs", {}).get("packages"), list), "rootfs.packages list is required")
        require(
            isinstance(profile.get("rootfs", {}).get("packages-init", {}).get("runit"), list),
            "rootfs.packages-init.runit list is required",
        )
        require(isinstance(profile.get("livefs", {}).get("packages"), list), "livefs.packages list is required")
        require(
            "artix-live-runit" in profile.get("livefs", {}).get("packages-init", {}).get("runit", []),
            "livefs.packages-init.runit must include artix-live-runit",
        )
        require("grub" in profile["rootfs"]["packages"], "rootfs must include grub bootloader files")
        require("artix-grub-live" in profile["livefs"]["packages"], "livefs must include Artix GRUB config files")
        require((ROOT / "iso-profiles/viyalo/root-overlay/usr/lib/os-release").is_file(), "root overlay must set VIYALO OS identity")
        require((ROOT / "iso-profiles/viyalo/root-overlay/usr/share/grub/themes/viyalo/theme.txt").is_file(), "root overlay must include the VIYALO GRUB theme")
        sddm_config = SDDM_CONFIG_PATH.read_text(encoding="utf-8")
        require("[Autologin]" in sddm_config, "live overlay sddm.conf needs an [Autologin] section")
        require("User=viyalo" in sddm_config, "live session must autologin as the published viyalo user")
        require("Session=lxqt.desktop" in sddm_config, "live overlay sddm.conf must start LXQt")
        require("MinimumUid=1000" in sddm_config, "live SDDM must not list the root account")
        require("Current=viyalo" in sddm_config, "live SDDM must use the VIYALO greeter after logout")
        branding = (OVERLAY / "etc/calamares/branding/viyalo/branding.desc").read_text(encoding="utf-8")
        require("slideshow:" in branding, "Calamares 3.4 branding must define a slideshow key")
        live_conf = (LIVE_OVERLAY / "etc/artools/live.conf").read_text(encoding="utf-8")
        require("LIVEUSER=viyalo" in live_conf, "artix-live must use the published viyalo live user")
        installed_sddm = (OVERLAY / "etc/sddm.conf").read_text(encoding="utf-8")
        require("[Theme]" in installed_sddm and "Current=viyalo" in installed_sddm,
                "installed sddm.conf must select the VIYALO greeter theme")
        require("SessionDir=/usr/share/viyalo/wayland-sessions" in installed_sddm,
                "installed sddm.conf must hide the Plasma Wayland session pulled in by Calamares")
        require("User=" not in installed_sddm, "installed sddm.conf must not enable autologin")
        require((OVERLAY / "usr/share/sddm/themes/viyalo/Main.qml").is_file()
                and (OVERLAY / "usr/share/sddm/themes/viyalo/theme.conf").is_file()
                and (OVERLAY / "usr/share/sddm/themes/viyalo/images/background.png").is_file(),
                "installed system must ship the VIYALO SDDM theme")
        require("GRUB_THEME=\"/usr/share/grub/themes/viyalo/theme.txt\"" in
                (OVERLAY / "etc/default/grub").read_text(encoding="utf-8"),
                "installed GRUB must use the VIYALO theme")
        require((OVERLAY / "usr/share/icons/hicolor/scalable/apps/viyalo.svg").is_file(),
                "the VIYALO icon must be installed into the hicolor icon theme")
        require(
            (LIVE_OVERLAY / "root/Desktop/install-viyalo-linux.desktop").is_file()
            and (LIVE_OVERLAY / "home/viyalo/Desktop/install-viyalo-linux.desktop").is_file(),
            "live overlay must place the installer icon on the desktop for both possible live users",
        )

        require("sddm" in profile["rootfs"]["packages"], "rootfs must include sddm")
        installer_packages = {"calamares", "calamares-extensions", "rsync"}
        require(
            installer_packages <= set(profile["rootfs"]["packages"]),
            "rootfs must include installer packages: "
            + ", ".join(sorted(installer_packages - set(profile["rootfs"]["packages"]))),
        )
        require("sddm-runit" in common["packages-init"]["runit"], "runit services must include sddm-runit")
        packages = set(profile["rootfs"]["packages"])
        lxqt_components = {
            "lxqt-session",
            "lxqt-panel",
            "lxqt-config",
            "lxqt-runner",
            "lxqt-globalkeys",
            "lxqt-notificationd",
            "lxqt-powermanagement",
            "lxqt-policykit",
            "lxqt-qtplugin",
            "lxqt-themes",
        }
        require(
            lxqt_components <= packages,
            "rootfs must list explicit LXQt components: " + ", ".join(sorted(lxqt_components - packages)),
        )
        require("networkmanager-runit" in common["packages-init"]["runit"], "NetworkManager runit service is required")
        installer = OVERLAY / "etc/calamares-offline"
        settings = load_mapping(installer / "settings.conf")
        sequence = settings.get("sequence", [])
        modules = [entry for phase in sequence for values in phase.values() for entry in values]
        settings_text = (installer / "settings.conf").read_text(encoding="utf-8")
        require("branding: viyalo" in settings_text, "Calamares must use VIYALO branding")
        for key in ("prompt-install", "dont-chroot", "oem-setup", "disable-cancel",
                    "disable-cancel-during-exec", "hide-back-and-next-during-exec", "quit-at-end"):
            require(
                any(line.strip().startswith(key + ":") for line in settings_text.splitlines()),
                f"Calamares settings.conf must set {key} explicitly",
            )
        require("oem-setup: false" in settings_text, "Calamares must run as an installer, not a setup tool")
        required_modules = {
            "welcome", "locale", "keyboard", "partition", "users", "summary", "mount",
            "unpackfs", "fstab", "luksbootkeyfile", "luksopenswaphookcfg", "initcpiocfg",
            "initcpio", "services-artix", "grubcfg", "bootloader", "postcfg", "umount",
        }
        require(
            required_modules <= set(modules),
            "Calamares sequence is missing modules: " + ", ".join(sorted(required_modules - set(modules))),
        )
        for before, after in (("fstab", "luksbootkeyfile"), ("luksbootkeyfile", "initcpiocfg"),
                              ("luksopenswaphookcfg", "initcpiocfg"), ("initcpiocfg", "initcpio"),
                              ("grubcfg", "bootloader")):
            require(modules.index(before) < modules.index(after),
                    f"Calamares must run {before} before {after}")
        grubcfg = load_mapping(installer / "modules/grubcfg.conf")
        require(grubcfg.get("overwrite") is False, "grubcfg must keep the VIYALO GRUB defaults")
        require("mkinitcpio-openswap" in profile["rootfs"]["packages"],
                "rootfs must include mkinitcpio-openswap for encrypted swap")
        require("services-systemd" not in modules, "Calamares must configure runit services, not systemd services")
        unpack = load_mapping(installer / "modules/unpackfs.conf").get("unpack", [])
        require(
            len(unpack) == 1 and unpack[0].get("sourcefs") == "squashfs" and unpack[0].get("destination") == "/",
            "Calamares must unpack the live root image into the target root partition",
        )
        services = load_mapping(installer / "modules/services-artix.conf").get("services", [])
        require(
            {service.get("name") for service in services} >= {"NetworkManager", "sddm"},
            "Calamares must enable NetworkManager and SDDM on the installed system",
        )
        displaymanager = (installer / "modules/displaymanager.conf").read_text(encoding="utf-8")
        require("  - sddm" in displaymanager, "installed system must use SDDM")
        require("gdm" not in displaymanager, "GDM must not be offered by the display manager module")
        require("desktopFile: lxqt.desktop" in displaymanager, "SDDM must default to the LXQt session")
        users = load_mapping(installer / "modules/users.conf")
        require(users.get("user", {}).get("shell") == "/bin/fish", "installed users must default to fish")
        group_names = {group.get("name") if isinstance(group, dict) else group
                       for group in users.get("defaultGroups", [])}
        require(not group_names & {"autologin", "nopasswdlogin"},
                "installed users must not join passwordless or autologin groups")
        require(users.get("passwordRequirements", {}).get("minLength", 0) >= 6,
                "installed passwords must be at least 6 characters")
        require(users.get("doAutologin") is False, "installed system must not reuse the live autologin")
        require(
            "viyalo" in users.get("user", {}).get("forbidden_names", []),
            "the live-only login name must be forbidden on installed systems",
        )
        require((OVERLAY / "etc/calamares").is_symlink(), "root overlay must select the offline Calamares configuration")
        launcher_path = LIVE_OVERLAY / "usr/bin/viyalo-installer"
        require(launcher_path.is_file() and launcher_path.stat().st_mode & 0o111,
                "live overlay must ship an executable installer launcher")
        launcher = launcher_path.read_text(encoding="utf-8")
        require("sudo /usr/bin/calamares" in launcher, "installer launcher must start Calamares through sudo")
        for root in ("/run", "/mnt", "/media"):
            require(root in launcher, f"installer launcher must search {root} for the live media")
        require("LiveOS/rootfs.img" in launcher, "installer launcher must locate the live root image")
        sudoers = (LIVE_OVERLAY / "etc/sudoers.d/49-viyalo-live").read_text(encoding="utf-8")
        require("viyalo ALL=(root) NOPASSWD: /usr/bin/calamares" in sudoers,
                "live sudoers rule must allow the live user to start Calamares without a root password")
        require(not (OVERLAY / "usr/bin/viyalo-installer").exists(),
                "the live-only installer launcher must not be installed to disk")
        menu_entry = LIVE_OVERLAY / "usr/share/applications/calamares-config-switcher.desktop"
        require(menu_entry.is_file(), "live desktop menu entry is required")
        menu_text = menu_entry.read_text(encoding="utf-8")
        require("Name=Install VIYALO Linux" in menu_text, "installer menu must use VIYALO branding")
        require("Name[ru]=Установить VIYALO Linux" in menu_text, "installer menu must have a Russian VIYALO name")
        require("Icon=viyalo" in menu_text, "installer menu must use the VIYALO icon")
        require(not (OVERLAY / "usr/share/applications/calamares-config-switcher.desktop").exists(),
                "the live-only installer menu entry must not be installed to disk")
        for name in ("home/viyalo/Desktop/install-viyalo-linux.desktop",
                     "root/Desktop/install-viyalo-linux.desktop"):
            require("Icon=viyalo" in (LIVE_OVERLAY / name).read_text(encoding="utf-8"),
                    f"{name} must use the VIYALO icon")
        live_items = LIVE_OVERLAY / "usr/bin/desktop-items"
        require(live_items.is_file() and live_items.stat().st_mode & 0o111, "live desktop setup must use the branded installer launcher")
        require("README.txt" in live_items.read_text(encoding="utf-8"), "live desktop setup must clean base documentation shortcuts")

        for package in ("dosfstools", "efibootmgr", "sudo"):
            require(package in profile["rootfs"]["packages"],
                    f"rootfs must include {package} for UEFI installation and user administration")
        finished = load_mapping(installer / "modules/finished.conf")
        require(finished.get("restartNowCommand") == "/usr/bin/reboot",
                "the finished page must reboot with a runit-compatible command")
        bootloader = load_mapping(installer / "modules/bootloader.conf")
        require(bootloader.get("efiBootLoader") == "grub" and bootloader.get("installHybridGRUB") is True,
                "bootloader must install hybrid GRUB for both UEFI and BIOS")
        require(bootloader.get("efiBootloaderId") == "viyalo", "the EFI bootloader ID must be VIYALO")
        wrapper = OVERLAY / "usr/lib/viyalo/grub-install"
        require(bootloader.get("grubInstall") == "/usr/lib/viyalo/grub-install"
                and wrapper.is_file() and wrapper.stat().st_mode & 0o111
                and "--no-nvram" in wrapper.read_text(encoding="utf-8"),
                "hybrid GRUB installs from BIOS mode need the executable --no-nvram wrapper")
        partition = load_mapping(installer / "modules/partition.conf")
        require(partition.get("lvm", {}).get("enable") is False or "lvm2" in packages,
                "LVM must stay disabled unless lvm2 is in the image")
        require(partition.get("createHybridBootloaderLayout") is True,
                "automatic partitioning must create a BIOS boot partition for hybrid GRUB")
        locale = load_mapping(installer / "modules/locale.conf")
        require(locale.get("geoip", {}).get("style") == "none", "the offline installer must not query GeoIP")
        machineid = load_mapping(installer / "modules/machineid.conf")
        require(machineid.get("systemd") is False, "the installed machine ID must not be systemd-specific")
        initcpio_cfg = load_mapping(installer / "modules/initcpiocfg.conf")
        require(initcpio_cfg.get("useSystemdHook") is False
                and not any(initcpio_cfg.get("hooks", {}).values()),
                "mkinitcpio must use the runit hook set without placeholder hooks")
        welcome = load_mapping(installer / "modules/welcome.conf")
        require(all(not welcome.get(key) for key in ("showSupportUrl", "showKnownIssuesUrl",
                                                     "showReleaseNotesUrl", "showDonateUrl")),
                "the welcome page must not show unrelated upstream URLs")
        desktop_settings = (OVERLAY / "usr/share/pcmanfm-qt/lxqt/settings.conf").read_text(encoding="utf-8")
        require("Wallpaper=/usr/share/backgrounds/viyalo/quiet-current.svg" in desktop_settings, "live desktop must default to the VIYALO wallpaper")
        require((OVERLAY / "etc/calamares-offline/branding/viyalo/branding.desc").is_file(), "VIYALO Calamares branding is required")
        icon = (OVERLAY / "usr/share/icons/hicolor/scalable/apps/viyalo.svg").read_text(encoding="utf-8")
        require('width="180" height="180"' in icon, "the VIYALO theme icon must be square")
        lxqt_conf = (OVERLAY / "etc/xdg/lxqt/lxqt.conf").read_text(encoding="utf-8")
        require("icon_theme=breeze-dark" in lxqt_conf and "[Palette]" in lxqt_conf,
                "LXQt must use light icons with the dark palette")
        require("IconThemeName=breeze-dark\n" in desktop_settings, "the desktop must use the dark icon theme")
        panel = (OVERLAY / "etc/xdg/lxqt/panel.conf").read_text(encoding="utf-8")
        require("icon=/usr/share/icons/hicolor/scalable/apps/viyalo.svg" in panel,
                "the panel menu button must show the VIYALO icon")
        require("apps\\size=3" in panel, "quick launch must offer files, terminal and browser")
        require("audioEngine=PulseAudio" in panel, "the volume plugin must use PipeWire-Pulse")
        applications = {"firefox", "featherpad", "nano", "lxqt-archiver", "network-manager-applet",
                        "pipewire", "wireplumber", "pipewire-pulse", "pipewire-alsa", "pavucontrol-qt"}
        require(applications <= packages,
                "rootfs must include: " + ", ".join(sorted(applications - packages)))
        sound = (OVERLAY / "etc/xdg/autostart/viyalo-pipewire.desktop").read_text(encoding="utf-8")
        require("Exec=artix-pipewire-launcher" in sound, "the session must start PipeWire")
        require("metadata::trust true" in live_items.read_text(encoding="utf-8"),
                "the live installer launcher must be marked as trusted")
        root_lxqt = (LIVE_OVERLAY / "root/.config/lxqt/lxqt.conf").read_text(encoding="utf-8")
        require("window_color=#F1F4EF" in root_lxqt, "the installer needs a light palette to stay readable")
        login1 = (OVERLAY / "usr/local/share/dbus-1/system-services/org.freedesktop.login1.service")
        require("Exec=/usr/bin/sv start /run/runit/service/logind" in login1.read_text(encoding="utf-8"),
                "D-Bus must activate elogind through runit, not start a second copy")
        require(profile["live-session"].get("autologin") is True, "live session autologin must be enabled")
        forbidden = re.compile(r"^(?:systemd(?:-.+)?|gdm(?:-.+)?)$")
        offenders = sorted(
            value
            for document in (common, profile)
            for value in walk_strings(document)
            if forbidden.fullmatch(value)
        )
        require(not offenders, "forbidden package/service entries found: " + ", ".join(offenders))
    except (OSError, yaml.YAMLError, ValueError) as error:
        print(f"Profile validation failed: {error}", file=sys.stderr)
        return 1

    print("Profile structure is consistent with the checked Artix buildiso profile layout.")
    print("SDDM is configured with runit; systemd and GDM package/service entries are absent.")
    print("This does not resolve package names or prove a successful ISO build.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
