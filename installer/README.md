# VIYALO graphical installer

The live image ships Calamares with the Artix extensions required to install a
runit system. Start **Install VIYALO Linux** from the live desktop menu or the
desktop icon. The launcher finds the boot medium's `LiveOS/rootfs.img` under
`/run`, `/mnt` or `/media`, links it to `/tmp/viyalo-install-rootfs.img`, and
starts Calamares. The live session runs as `viyalo` / `viyalo` and the launcher
uses pkexec; a live-only polkit rule in `live-overlay/etc/polkit-1/rules.d/`
allows that without asking for a (nonexistent) root password. A root recovery
shell can start Calamares directly.

Calamares copies the live root image to the selected root partition, then
configures the locale, keyboard, user, network, initramfs, services, GRUB
bootloader and first boot. Automatic erase and manual partitioning are both
available. The explicit partition and bootloader configs create a GPT layout
with an EFI System Partition and a BIOS boot partition, so the same image can
install in UEFI and BIOS mode. `dosfstools` and `efibootmgr` are part of the
root filesystem for that reason.

Configuration and launch files:

- `iso-profiles/viyalo/root-overlay/etc/calamares-offline/` — settings, branding and module overrides used in the live session and on the target.
- `iso-profiles/viyalo/live-overlay/usr/bin/viyalo-installer` — live-only launcher.
- `iso-profiles/viyalo/live-overlay/usr/share/applications/calamares-config-switcher.desktop` — live-only menu entry.

The VIYALO configuration is explicit rather than inherited from upstream
defaults: SDDM is the only display manager, starts LXQt with the VIYALO greeter
theme, the installed user gets `fish` as the shell, and live autologin is not
copied to the installed system. The live-only login name `viyalo` is refused in
the installer. Runit services are enabled through the Artix `services-artix`
module; no systemd module is used. The finished page reboots with
`/usr/bin/reboot`, machine IDs and initramfs hooks are runit-safe, GeoIP is
disabled, and only the VIYALO icon is used for the installer entry.
`scripts/validate-profile.py` checks these settings along with the rest of the
profile.

A full installation from the 20261126 preview still needs to be validated on
UEFI and BIOS targets, including automatic and manual partitioning and the
first installed boot.
