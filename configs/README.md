# LXQt configuration

The profile overlay installs the VIYALO LXQt theme and default appearance configuration, logo and wallpaper. The desktop defaults use the dark palette, Fusion widget style and Breeze Dark icons.

SDDM with Artix `sddm-runit` integration is the display manager in the current profile. Installed systems offer X11 sessions only; see `installer/README.md`. GDM was excluded because the Artix package depends on systemd.

The LXQt theme follows the documented global theme directory and palette formats. It is still an initial design and should be reviewed further before release.

`etc/xdg/lxqt/panel.conf` in the profile overlay sets the VIYALO menu button, quick launch entries (file manager and terminal) and the ALSA volume backend.
