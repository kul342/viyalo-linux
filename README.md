# VIYALO Linux

**Lightweight. Independent. Simple.**

VIYALO Linux is a lightweight x86_64 desktop distribution based on Artix Linux with runit, LXQt and a restrained dark visual style. The live ISO includes a Calamares graphical installer for installing the system to a computer. This is an engineering preview, not a release; an end-to-end disk installation still needs validation on real target layouts before general use.

## Design goals

- Keep the default installation small and purposeful.
- Use Artix repositories and runit service packages; do not introduce systemd.
- Track package choices and system configuration in version control.
- Keep branding original and consistent across the desktop, login screen, GRUB and installation media.
- Record the rolling base and package inputs for each image.

## Initial platform

| Area | Choice |
| --- | --- |
| Base | Artix Linux |
| Architecture | x86_64 |
| Init and service supervision | runit |
| Desktop | LXQt |
| Display manager | SDDM with runit service and the VIYALO greeter theme |
| Package manager | pacman |
| Shell | fish |
| Terminal | QTerminal |
| File manager | PCManFM-Qt |
| Target filesystem | ext4 |

The ext4 choice is an installation target, not a requirement for the live ISO filesystem. Package availability and dependencies must be checked against the selected Artix repositories at build time.

## Repository map

- `iso/` — Artix `buildiso` design and build notes.
- `iso-profiles/` — Artix profile data consumed by `buildiso`.
- `packages/` — human-readable package proposals by role.
- `configs/` — system and desktop configuration intended for the image.
- `branding/` — original VIYALO logos, wallpapers, palette and theme assets.
- `scripts/` — profile validation, build preflight and the VIYALO live boot branding patch.
- `docs/` — design and engineering notes.
- `installer/` — graphical installation flow and usage notes.

## Artix tooling and profile

The ISO was assembled with Artix `artools-iso` and `buildiso`, not Archiso. The profile is `iso-profiles/viyalo/profile.yaml`. Runit service integrations are kept under `packages-init.runit`, with `artix-live-runit` for the live environment. Build tools and downloaded packages used for this build are kept in the ignored `work/` directory; no host packages were installed.

GDM was excluded because its Artix package depends on systemd. The profile uses SDDM with Artix `sddm-runit`. The live account is `viyalo` / `viyalo`, for the live session only; the launcher elevates with pkexec and a live-only polkit rule so no root password prompt appears. The image was built from current Artix repositories; package versions and repository state have not yet been captured as a reproducible lockfile. `scripts/preflight-build.sh` checks profile inputs without changing the host.

## Installer

Calamares runs from the VIYALO-branded launcher on the live desktop. The configuration under `iso-profiles/viyalo/root-overlay/etc/calamares-offline/` is explicit rather than inherited from upstream examples: the installer unpacks `LiveOS/rootfs.img`, enables NetworkManager and SDDM through runit, installs SDDM with LXQt, gives installed users fish, and does not carry over the live autologin or live credentials. The live-only launcher and menu entry live in `live-overlay/` and are not copied to disk.

Explicit module configuration covers hybrid GRUB for UEFI and BIOS, GPT EFI/bios-boot partitioning, `dosfstools` and `efibootmgr`, offline locale/GeoIP settings, runit-safe initramfs and machine-ID handling, and a reboot command that does not require systemd. VIYALO icons are installed into the hicolor theme, and installed systems get the VIYALO GRUB and SDDM themes. `scripts/validate-profile.py` checks these invariants along with the rest of the profile.

## Planned ISO workflow

1. Capture package versions and repository state so the image can be reproduced.
2. Test installation across UEFI and BIOS, automatic and manual partitioning, and confirm the first installed boot.

The current preview ISO is `iso-output/viyalo/viyalo-linux-runit-20261126-x86_64.iso`; its SHA-256 is recorded beside the image as `.sha256`. It supersedes the 20261124 and 20261125 previews and carries the completed installer configuration, branded login/GRUB themes, missing icon fixes and the installer package closure. UEFI boot, runit startup, SDDM autologin and the LXQt desktop were checked in QEMU on the earlier image; the 20261126 image was rebuilt from the same chroots with the updated installer and overlay files and has not yet had a full disk-installation test. Rootless builds must map subordinate user and group IDs so SquashFS retains the live user's home ownership. The build did not format disks or alter the host bootloader.

## Current status

The VIYALO runit LXQt image has been assembled and its branded live desktop checked in QEMU on an earlier preview. The graphical installer configuration is complete: it locates the live root image, uses VIYALO branding and icons, enables NetworkManager and SDDM through runit, installs SDDM with LXQt and the VIYALO greeter theme, gives installed users fish, supports UEFI and BIOS targets, and does not carry over the live autologin or live credentials. A complete disk installation still needs validation across UEFI/BIOS and automatic/manual partitioning before release.

## References

- [Artix package information for `artools-iso`](https://packages.neoarchlinux.org/artools-iso) — package metadata and `buildiso` listing.
- [Artix package information for GDM](https://packages.neoarchlinux.org/gdm) — current metadata lists `systemd` dependencies; `gdm-runit` only adds service files.
- [Artix package information for `dbus-runit`](https://packages.neoarchlinux.org/dbus-runit).
- [Artix package information for SDDM](https://packages.neoarchlinux.org/sddm) includes `sddm-runit`.
- [Artix `buildiso` profile example](https://raw.githubusercontent.com/Euri-Linux/euri-iso/master/iso-profiles/antergos/profile.yaml) — community example used to inspect the current profile structure; it is not an official Artix specification.
- [Artix artools source mirror](https://github.com/artix-linux/artools) — archived historical mirror; current package contents and local help take precedence.
