# VIYALO graphical installer

The live image ships Calamares with the Artix extensions required to install a
runit system. Start **Install VIYALO Linux** from the live desktop menu or the
desktop icon.

## Launch

The launcher finds the boot medium's `LiveOS/rootfs.img` under `/run`, `/mnt`
or `/media`, links it to `/tmp/viyalo-install-rootfs.img`, and starts Calamares
with `sudo`. The live-only rule in
`live-overlay/etc/sudoers.d/49-viyalo-live` allows the `viyalo` user to run
`/usr/bin/calamares` without a password. Neither the rule nor the launcher is
installed to disk.

## What the user can choose

- Erase disk or manual partitioning. The root filesystem defaults to ext4.
- No swap (default), swap with or without hibernation, or a swap file.
- Full-disk encryption (LUKS1). GRUB asks for the passphrase at boot, using the
  US keyboard layout.
- Account name, computer name, user password and a separate root password.
  Passwords need at least 6 characters. The login name `viyalo` is refused.

LVM is disabled because `lvm2` is not in the image. Secure Boot is not
supported.

The live session gives root a light Qt palette
(`live-overlay/root/.config/lxqt/lxqt.conf`) because Calamares draws partition
labels in dark text.

## Install sequence

`settings.conf` defines the order. The parts that matter for booting:

1. `partition`, `mount`, `unpackfs` copy the live root image to the target.
2. `fstab` writes `fstab` and `crypttab`.
3. `luksbootkeyfile` adds a key file so the passphrase is asked only once, and
   `luksopenswaphookcfg` configures encrypted swap.
4. `initcpiocfg`, `initcpio` build the initramfs with the matching hooks. The
   `openswap` hook comes from `mkinitcpio-openswap`.
5. `users`, `displaymanager`, `services-artix` create the account and enable
   NetworkManager and SDDM.
6. `grubcfg` adds `cryptdevice`, `resume` and cryptodisk settings to
   `/etc/default/grub`; `bootloader` installs GRUB.

## UEFI and BIOS

Automatic partitioning creates a GPT table with an EFI System Partition and a
BIOS boot partition, and GRUB is installed for both firmware types.
`/usr/lib/viyalo/grub-install` wraps `grub-install`: when the installer was
booted in BIOS mode there are no EFI variables, so it adds `--no-nvram`. UEFI
firmware then uses the fallback loader in `EFI/BOOT`.

## Installed system

SDDM uses the VIYALO greeter and offers X11 sessions. Calamares pulls Plasma
libraries into the image, including a Wayland session that SDDM would
preselect, so `/etc/sddm.conf` points the Wayland session directory at a path
that does not exist. Live autologin and live credentials are not copied. The
user belongs to `wheel` for `sudo` and to no autologin or passwordless group.

## Files

- `iso-profiles/viyalo/root-overlay/etc/calamares-offline/` — settings, branding and module overrides, used in the live session and on the target.
- `iso-profiles/viyalo/root-overlay/usr/lib/viyalo/grub-install` — bootloader wrapper.
- `iso-profiles/viyalo/live-overlay/usr/bin/viyalo-installer` — live-only launcher.
- `iso-profiles/viyalo/live-overlay/usr/share/applications/calamares-config-switcher.desktop` — live-only menu entry.

`scripts/validate-profile.py` checks the configuration. Test status is in the
top-level [README](../README.md#current-status).

## Troubleshooting

The installer log is `/root/.cache/calamares/session.log` in the live session.
Read it with `su -` (live root password: `viyalo`).
