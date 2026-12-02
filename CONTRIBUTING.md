# Contributing to VIYALO Linux

VIYALO Linux is an engineering preview, and testing reports are as useful as code.

## Ground rules

- Keep the base Artix with runit. Do not add systemd or anything that depends on it (this is why GDM is excluded; see [docs/decisions.md](docs/decisions.md)).
- Keep the default install small. Explain why a new package belongs in the image.
- Track every configuration change in the profile overlays, not only in a running image.
- Original branding only; see [branding/README.md](branding/README.md).

## Before you open a pull request

```sh
python3 -B scripts/validate-profile.py   # needs python-yaml
./scripts/preflight-build.sh             # also checks local build tools
```

The same validator runs in CI. It checks structure only; it does not resolve packages or build an image. If you changed the installer, the boot path or the package list, say how you tested it (QEMU/KVM, firmware mode, disk setup).

## Building an image

See [iso/README.md](iso/README.md). Builds use Artix `artools-iso` in a user namespace; the toolchain lives in the ignored `work/` directory.

## Reporting problems

Open an issue and include the image name (for example `20261130.1`), how you booted it (QEMU, USB, firmware mode) and, for installer failures, `/root/.cache/calamares/session.log` from the live session.
