# Ro-ASD Defaults Ownership Contract v1

Status: Step 4A policy foundation.

## Goal

`ro-asd-defaults` owns only distribution defaults that are neither identity,
trust, repository, kernel, package-composition nor visual-theme assets.

The package must not create or rewrite per-user configuration. KDE system-wide
defaults should use the normal XDG/KConfig cascade so a user's
`~/.config` value remains higher precedence.

## Core rules

1. Never write into an existing user's home directory.
2. Do not seed `/etc/skel/.config` in v1.
3. Do not use KConfig immutable markers (`[$i]`) for ordinary distro defaults.
4. System administrator editable files under `/etc` must be packaged as
   `%config(noreplace)`.
5. Do not replace files owned by Fedora `kde-settings` or another Ro-ASD
   component.
6. A new default must have exactly one owner.

## Ownership matrix

| Domain | Owner |
| --- | --- |
| Visual appearance, Plasma themes, wallpapers, icons, cursors, Plymouth | `ro-theme` |
| Distribution identity and logos | `ro-asd-branding` |
| Release metadata | `ro-asd-release` |
| DNF repositories | `ro-asd-repos` |
| Public trust keys | `ro-asd-keyring` |
| Kernel selection/fallback | `ro-asd-kernel-policy` |
| Package/profile composition | `ro-asd-desktop-standard` |
| Non-visual desktop/system defaults not owned above | `ro-asd-defaults` |
| Application-specific defaults | The application package itself |

## Existing Ro-Theme overlap

Today `ro-theme` owns the following system files and also has a script that
writes corresponding settings into existing user homes:

- `/etc/xdg/kdeglobals`
- `/etc/xdg/plasmarc`
- `/etc/xdg/ksplashrc`
- `/etc/xdg/kscreenlockerrc`
- `/etc/xdg/kwinrc`

Until Ro-Theme is refactored, these paths are deliberately reserved away from
`ro-asd-defaults`. Step 4A does not duplicate or replace them.

The long-term target is to keep appearance defaults system-wide and cascading,
without a package post-install script rewriting user-owned files.

## Why no /etc/skel

Copying application config into `/etc/skel` turns a distro default into a
user-owned snapshot at account creation time. Future package changes then
cannot cleanly evolve that default, while the copied file may mask newer
system-wide values. The XDG/KConfig cascade is preferred for settings that
support it.

## First package version

`ro-asd-defaults 0.1.0` ships only the machine-readable ownership contract.
It intentionally changes no desktop behavior. Later releases may add concrete
defaults one domain at a time after ownership and upgrade behavior are tested.

## Owned defaults

| Version | File | Setting | Decision |
| --- | --- | --- | --- |
| 0.2.0 | `/etc/xdg/ksmserverrc` | `[General] confirmLogout=false` | 2026-12-12: no logout/shutdown confirmation screen |
| 0.3.0 | `/etc/xdg/kde-mimeapps.list` | `[Default Applications]` image/\*, video/\* → `ro-gallery.desktop` | 2026-12-15 (Faz 2): Gwenview/Dragon ship no more; Ro-Gallery opens images and videos |
| 0.4.0 | `/etc/xdg/kde-mimeapps.list` | `[Default Applications]` audio/\* → `org.roasd.RoMusic.desktop` | 2026-12-18: Elisa ships no more; Ro-Music opens audio files |
| 0.5.0 | `/etc/xdg/mimeapps.list` | Replaces `/etc/xdg/kde-mimeapps.list` with the same image/video/audio rows; `x-scheme-handler/appstream`, `x-scheme-handler/flatpak+https`, `application/x-rpm`, `application/vnd.flatpak.ref`, `application/vnd.flatpak.repo` → `org.projectro.RoStore.desktop` | 2026-12-16/18: Discover and PackageKit ship no more; Ro-Store takes over (Ark also claims `application/x-rpm`). Exact list in `defaults-policy-v1.json` `default_applications` |
| 0.3.0 | `/etc/xdg/kglobalshortcutsrc` | `[services][org.ro_asd.ro_screenshot.desktop]` Print, Shift+Print, Alt+Print; `CaptureLastRegion=none` | 2026-12-15 (Faz 2): Spectacle ships no more; Print runs ro-ScreenShot. Global Ctrl+Shift+R would steal browser hard-reload |
| 0.5.1 | `/etc/xdg/ksmserverrc` | `[General] confirmLogout=true` | 2026-12-19: confirmation screen on by default again; can be turned off in System Settings > Session |
| 0.6.0 | `/usr/lib64/firefox/browser/defaults/preferences/00-ro-asd-defaults.js`, `/usr/lib64/firefox/distribution/extensions/`, `/usr/share/ro-asd/firefox/bookmarks.html` | Home page `about:home`, no pinned tile, language from the system, one Ro-ASD bookmark in new profiles | 2026-12-22: Fedora's start page, tile and bookmarks removed; plain defaults, no enterprise policy |

Session behavior (confirmation, session restore) belongs to `ro-asd-defaults`;
the look of the logout screen stays with `ro-theme` (Ro-Theme-Docs
`tema/13-logout-screen.md`). Fedora's `kde-settings` keeps its own
`ksmserverrc` in `/usr/share/kde-settings/kde-profile/default/xdg/`, which
`/etc/xdg` overrides key by key; that file is not replaced.

Default applications use `/etc/xdg/mimeapps.list`. Fedora's `kde-settings`
ships its own `kde-mimeapps.list` (Gwenview, Dragon, Discover) in
`/usr/share/kde-settings/kde-profile/default/xdg/` and `plasma-desktop` ships
`/usr/share/applications/kde-mimeapps.list` (appstream → Discover). The XDG
lookup is directory-major: `/etc/xdg` comes first in `XDG_CONFIG_DIRS` and every
config directory comes before the data directories, so the Ro-ASD file wins type
by type and neither Fedora file is replaced. The file is the generic
`mimeapps.list`, not `kde-mimeapps.list`, because `[Added Associations]` is only
valid in the non-desktop-specific file (GLib rejects it otherwise); Ro-Gallery's
desktop file has no `MimeType` yet and needs those associations. A user's
`~/.config/mimeapps.list` always wins.

Global shortcuts use the `[services]` group of `kglobalshortcutsrc`.
kglobalacceld loads these groups before the desktop files under
`/usr/share/kglobalaccel/`, so ro-ScreenShot keeps Print even if Spectacle is
installed later.

Firefox belongs here because Fedora's package, not a Ro-ASD one, ships it;
`ro-theme` keeps only its colours. Fedora's `firefox-redhat-default-prefs.js`
is not replaced: Firefox reads every file in the
directory in reverse alphabetical order and the last one wins, hence the `00-`
prefix.
Fedora's bookmarks are compiled into Firefox, so replacing the
`fedora-bookmarks` package would change nothing; `browser.bookmarks.file` makes
a new profile import the Ro-ASD file instead. Existing profiles keep their
bookmarks.

Fedora's launcher links the language pack into `~/.config/mozilla/extensions`,
but Firefox 162 looks in `~/.mozilla/extensions`, so a new profile opened in
English and asked to switch. `distribution/extensions/locale-<language>` holds
links to the packs of `firefox-langpacks` (list: `firefox/langpacks.txt`);
Firefox installs only the one matching the system language. The empty
`locale-en-US` keeps an English system from picking `en-CA` or `en-GB`.
