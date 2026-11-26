# Project decisions

## Identity

The project name is **VIYALO Linux**. The slogan is **Lightweight. Independent. Simple.** Branding assets are original SVG artwork in `branding/`.

## Base and init

Artix Linux with runit remains the target. Do not install systemd or build a profile that pulls it in transitively.

## Display manager

GDM was requested, but current Artix GDM metadata includes a systemd dependency. Use SDDM with Artix `sddm-runit` service integration to meet the requested display manager while retaining runit. GDM remains excluded because its Artix package depends on systemd. Package resolution and graphical startup still need validation in an Artix VM.

## Live session

The live image uses the `viyalo` account with the published live-only password `viyalo` and autologin. Do not reuse these credentials in an installed system.

## Installer and themes

The live launcher is live-only and starts Calamares through pkexec from the `viyalo` account. Installed systems keep no live credentials or autologin, get the VIYALO GRUB theme and SDDM greeter, and use fish and runit services. Installer module configs are explicit so UEFI/BIOS installation does not depend on upstream example defaults or systemd commands.

## ISO strategy

Use Artix `artools-iso` / `buildiso` and Artix profile data. Do not use Archiso as the project build system. Validate package resolution and runit service behavior in an Artix build environment before release.
