# VIYALO Linux

**Lightweight. Independent. Simple.**

VIYALO Linux is a lightweight x86_64 desktop distribution based on Artix Linux with runit, LXQt and a restrained dark visual style. The live ISO includes a Calamares graphical installer for installing the system to a computer. This is an engineering preview, not a release: installation has been tested in QEMU only, and some paths are still untested (see [Current status](#current-status)).

![VIYALO live desktop](docs/screenshots/desktop.png)

| Boot menu | Installer |
| --- | --- |
| ![Boot menu](docs/screenshots/boot-menu.png) | ![Installer](docs/screenshots/installer.png) |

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

GDM was excluded because its Artix package depends on systemd. The profile uses SDDM with Artix `sddm-runit`. The live account is `viyalo` / `viyalo`, for the live session only; the installer launcher elevates with `sudo`, and a live-only sudoers rule lets that account start Calamares without a password. The image was built from current Artix repositories; the package versions of the 20261130.1 image are recorded in [packages/lock-20261130.1.txt](packages/lock-20261130.1.txt) (`scripts/capture-lock.sh` regenerates it). The repositories are rolling and the mirror date is not pinned, so this is a record, not yet an installable lockfile. `scripts/preflight-build.sh` checks profile inputs without changing the host.

## Installer

Start **Install VIYALO Linux** on the live desktop. The installer offers automatic (erase disk) and manual partitioning, optional swap, and optional full-disk encryption (LUKS1). It creates a GPT layout that boots in both UEFI and BIOS mode, enables NetworkManager and SDDM through runit, and creates a user with the fish shell. Passwords must be at least 6 characters. LVM is disabled and Secure Boot is not supported. Details are in [installer/README.md](installer/README.md).

## Current preview

[`viyalo-linux-runit-20261130.1-x86_64.iso`](https://github.com/kul342/viyalo-linux/releases/tag/v20261130.1) (GitHub pre-release, SHA-256 attached). Local builds appear in `iso-output/viyalo/`. It supersedes the earlier previews. In the 20261126 image the staged build tree had not received the Qt5 greeter packages or the current `sudo` launcher.

## Current status

The 20261130.1 image upgraded the staged system from the current Artix repositories (the kernel was held at its earlier version) and added Firefox, FeatherPad, nano, LXQt Archiver, the NetworkManager tray applet and PipeWire.

Tested on 30 November 2026 in QEMU/KVM with a virtual network card and sound card:

- Live session: desktop, network connection, a web page in Firefox, and audio playback (the signal was captured at the virtual sound card).
- Installation booted in UEFI mode, erase disk, swap without hibernation, encryption: installed and booted.
- Installed system: the first boot had no sound because a second elogind copy raced the runit service. After adding the D-Bus activation override inside that system and rebooting, login, network and audio playback worked. The final image contains the same override; it was not reinstalled after that change.

Tested on 27 November 2026 with the 20261127 image and not repeated since: installation from BIOS mode without encryption, and booting installed systems in both UEFI and BIOS mode.

Not tested yet: manual partitioning, swap file, hibernation, Wi-Fi, USB boot and real hardware.

Known issues:

- The login screen shown after logging out of the live session uses the default SDDM theme. The cause is that the live `sddm.conf` had no `[Theme]` section; it now selects the VIYALO greeter, but this is not confirmed until the next image is built.
- The "About" button (the small ⓘ at the bottom of the installer sidebar) is dark on the dark sidebar.
- The image carries `kwin` and `plasma-workspace` (about 94 MB installed). The chain is `calamares` → `plasma-integration` → `xdg-desktop-portal-kde` → `plasma-workspace` → `kwin`; removing it needs a custom Calamares package.

## Planned work

1. Test the remaining installation paths, Wi-Fi and real hardware.
2. Pin the repository snapshot so the image can be rebuilt from the package lock.
3. Rebuild the image to confirm the login-screen fix and fix the "About" button.

## License

GPL-3.0, see [LICENSE](LICENSE). The SDDM greeter reuses the Elarun QML layout (GPL-2.0-or-later); its credit is in `metadata.desktop`. Packages in the ISO keep their own licenses.

## References

- [Artix package information for `artools-iso`](https://packages.neoarchlinux.org/artools-iso) — package metadata and `buildiso` listing.
- [Artix package information for GDM](https://packages.neoarchlinux.org/gdm) — current metadata lists `systemd` dependencies; `gdm-runit` only adds service files.
- [Artix package information for `dbus-runit`](https://packages.neoarchlinux.org/dbus-runit).
- [Artix package information for SDDM](https://packages.neoarchlinux.org/sddm) includes `sddm-runit`.
- [Artix `buildiso` profile example](https://raw.githubusercontent.com/Euri-Linux/euri-iso/master/iso-profiles/antergos/profile.yaml) — community example used to inspect the current profile structure; it is not an official Artix specification.
- [Artix artools source mirror](https://github.com/artix-linux/artools) — archived historical mirror; current package contents and local help take precedence.
