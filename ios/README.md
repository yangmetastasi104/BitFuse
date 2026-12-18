# BitFuse for iOS

`BitFuse-1.9.2-ios-unsigned.ipa` — BitFuse 1.9.2 (build 37) for iPhone and iPad.
**Unsigned**: no Apple signing identity exists for this project, so the archive
carries no `_CodeSignature` and no provisioning profile. It installs after a
sideload tool signs it with a certificate the device trusts.

| | |
|---|---|
| Bundle identifier | `com.music.bitfuse` (widget: `com.music.bitfuse.widget`) |
| Version | 1.9.2 (37) |
| Minimum iOS | 18.0 |
| Architectures | arm64 (device) |
| URL scheme | `bitfuse://` |
| Size | 13.7 MB |

## Where the binary comes from

This IPA is compiled from source, not repackaged from an upstream release.

The BitFuse Android app has no iOS target. The iOS app is the GPL-3.0 iOS port
of BitChord — [flyingsquirrel0419/BitChord](https://github.com/flyingsquirrel0419/BitChord) —
forked to `yangmetastasi104/BitChord` and rebranded at source level. The Swift
app, the Kotlin/Native shared framework and the Rust native core are all built
from that tree, then archived with `xcodebuild` and packaged unsigned.

- Source commit: `9e91c947040f7bcff49d1b40425bbdf2289b76e3`
  (`yangmetastasi104/BitChord`, branch `main`)
- CI run: <https://github.com/yangmetastasi104/BitChord/actions/runs/50408565974>
- Toolchain: GitHub Actions `macos-26` runner, Xcode 26.6, Swift 5 mode,
  Kotlin 2.4.10, Rust stable
- Build command: see [`BUILD.md`](BUILD.md)

The `BitFuseRevision` key in the packaged `Info.plist` is `9e91c947040f`, so the
installed app can be traced back to that commit.

## What the source rebrand changes

- Bundle and widget identifiers → `com.music.bitfuse`,
  `com.music.bitfuse.widget`; App Group → `group.com.music.bitfuse`
- Product name, display name, executable names → `BitFuse` / `BitFuseWidget`
- URL scheme → `bitfuse://`
- Version → 1.9.2 (37), matching the Android release
- App icon and in-app header logo → rendered from BitFuse's Android adaptive
  icon
- Kotlin package and framework names → `com.music.bitfuse`,
  `BitFuseShared`
- Updater and release URLs → `yangmetastasi104/BitFuse`
- Localized string values → `BitFuse`

## Build differences from upstream

The upstream CI targets `xcode-27`. That hosted runner label was not available
to this account, so the tree is built on `macos-26` with Xcode 26.6. Two iOS
27-only integrations are therefore compiled out through `canImport` guards:

- `NowPlaying` (MediaSession lock-screen integration) — falls back to the
  MediaPlayer path, which is upstream's own iOS 18–26 path
- `MusicUnderstanding` (iOS 27 Automix analysis overlay) — Automix falls back
  to the Rust DSP / Beat This path, also upstream's own fallback

Everything else is the upstream 1.1.2 source, rebranded. No app logic was
rewritten.

## Historical: prebuilt-IPA rebrand

Before the source build, `rebrand_ios.py` in this folder produced an IPA by
patching the upstream `BitChord-1.1.2-build71-ios-unsigned.ipa` (bundle id,
names, version, icons, string tables). That archive is superseded by the
source-built IPA attached to `v1.9.2`; the script is kept for reference.

## Install

Any tool that re-signs an IPA works: Sideloadly, AltStore/SideStore, Feather,
or a paid developer certificate through Xcode. The device must be able to trust
the signing certificate.

A free Apple ID certificate expires after 7 days and permits 3 apps. Because the
signature is the installer's, the app-group entitlement upstream uses for its
widget is not present unless the signing profile carries it — the widget then
has no shared container.

## License

GPL-3.0, inherited from BitChord. Upstream source:
<https://github.com/flyingsquirrel0419/BitChord>. Fork, build notes and release
pipeline: <https://github.com/yangmetastasi104/BitChord>.
