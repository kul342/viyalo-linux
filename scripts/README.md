# Helper scripts

## `validate-profile.py`

Parses the common and VIYALO profile YAML, checks required buildiso profile sections, and requires SDDM and its runit integration, and rejects systemd or GDM entries. It also validates the Calamares module overrides (hybrid GRUB, offline locale, runit-safe reboot/machine-ID/initramfs), the installer package closure, the live-only launcher placement, the VIYALO icon, GRUB theme and installed SDDM theme. It needs Python 3 and PyYAML (`python-yaml` on Artix). This is a structural check only; it does not query repositories or resolve package dependencies.

## `preflight-build.sh`

Runs the profile validator, then checks for project inputs and local Artix ISO build/VM tools. It reports missing prerequisites and exits nonzero when the environment is incomplete. It does not install packages, modify system files, or build the ISO.

Run from any directory:

```sh
./scripts/preflight-build.sh
```

Passing it does not replace pacman package resolution or a QEMU boot test.
