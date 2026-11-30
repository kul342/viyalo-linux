# VIYALO Linux

**Lightweight. Independent. Simple.**

VIYALO Linux is a lightweight x86_64 desktop distribution based on Artix Linux with runit, LXQt and a restrained dark visual style. The live ISO includes a Calamares graphical installer for installing the system to a computer. This is an engineering preview, not a release: installation has been tested in QEMU only, and some paths are still untested (see [Current status](#current-status)).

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

GDM was excluded because its Artix package depends on systemd. The profile uses SDDM with Artix `sddm-runit`. The live account is `viyalo` / `viyalo`, for the live session only; the installer launcher elevates with `sudo`, and a live-only sudoers rule lets that account start Calamares without a password. The image was built from current Artix repositories; package versions and repository state have not yet been captured as a reproducible lockfile. `scripts/preflight-build.sh` checks profile inputs without changing the host.

## Installer

Start **Install VIYALO Linux** on the live desktop. The installer offers automatic (erase disk) and manual partitioning, optional swap, and optional full-disk encryption (LUKS1). It creates a GPT layout that boots in both UEFI and BIOS mode, enables NetworkManager and SDDM through runit, and creates a user with the fish shell. Passwords must be at least 6 characters. LVM is disabled and Secure Boot is not supported. Details are in [installer/README.md](installer/README.md).

## Current preview

`iso-output/viyalo/viyalo-linux-runit-20261130-x86_64.iso`, with its SHA-256 in the `.sha256` file beside it. It supersedes the earlier previews. In the 20261126 image the staged build tree had not received the Qt5 greeter packages or the current `sudo` launcher.

## Current status

Tested on 27 November 2026 in QEMU/KVM without a network device, using builds of the 20261127 image (installation was not repeated for 20261130):

| Installer booted as | Disk setup | Result |
| --- | --- | --- |
| UEFI | erase, swap without hibernation, encryption | installed; booted in UEFI and BIOS mode; LXQt login worked; root and swap were encrypted |
| BIOS | erase, no swap, no encryption | installed; booted in BIOS mode with LXQt login; reached the greeter in UEFI mode with blank NVRAM |

Fixes for the default login session and the BIOS-mode bootloader were made during this testing. The first installation predates both; the session fix was applied by hand inside that VM and confirmed. The 20261127 image differs from the second tested build only in the boot menu name (`bootloaderEntryName`). The 20261130 image adds the icon, panel and dark palette fixes, which were checked in a live session.

Not tested yet: manual partitioning, swap file, hibernation, networking on the installed system, USB boot and real hardware.

Known issues:

- Sound output has not been tested. The volume control uses ALSA; no PulseAudio-compatible server is started in the session.
- The login screen shown after logging out of the live session uses the default SDDM theme.

## Planned work

1. Test the remaining installation paths, networking and real hardware.
2. Capture package versions and repository state so the image can be reproduced.

## References

- [Artix package information for `artools-iso`](https://packages.neoarchlinux.org/artools-iso) — package metadata and `buildiso` listing.
- [Artix package information for GDM](https://packages.neoarchlinux.org/gdm) — current metadata lists `systemd` dependencies; `gdm-runit` only adds service files.
- [Artix package information for `dbus-runit`](https://packages.neoarchlinux.org/dbus-runit).
- [Artix package information for SDDM](https://packages.neoarchlinux.org/sddm) includes `sddm-runit`.
- [Artix `buildiso` profile example](https://raw.githubusercontent.com/Euri-Linux/euri-iso/master/iso-profiles/antergos/profile.yaml) — community example used to inspect the current profile structure; it is not an official Artix specification.
- [Artix artools source mirror](https://github.com/artix-linux/artools) — archived historical mirror; current package contents and local help take precedence.
