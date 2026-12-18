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
| Size | 21.1 MB |

## Where the binary comes from

The BitFuse Android app has no iOS target. This build is the GPL-3.0 iOS port of
BitChord — [flyingsquirrel0419/BitChord](https://github.com/flyingsquirrel0419/BitChord),
release `v1.1.2`, asset `BitChord-1.1.2-build71-ios-unsigned.ipa` — rebranded to
BitFuse. Upstream ships that IPA unsigned on purpose; nothing was cracked,
patched or re-signed to obtain it.

`rebrand_ios.py` in this folder is the whole transformation, and it is
reproducible: it takes the upstream unsigned IPA and writes the archive that is
attached to the release. The Mach-O binaries are not modified.

## What the rebrand changes

- `CFBundleIdentifier` → `com.music.bitfuse`, widget → `com.music.bitfuse.widget`
- `CFBundleName` / `CFBundleDisplayName` → `BitFuse`, widget → `BitFuse Widget`
- Version → 1.9.2 (37), matching the Android release
- URL scheme → `bitfuse`; the Discord partner scheme is dropped
- App icon → BitFuse's adaptive icon (`ic_launcher_background` +
  `ic_launcher_foreground`) flattened to the four iPhone/iPad sizes
- Localized string tables: `BitChord` → `BitFuse` in the displayed values;
  an `en.lproj` is synthesized because the upstream build had no English table
  (its keys are the English text)
- First-party framework identifiers → `com.music.bitfuse.*`
- Executables renamed `BitChord` → `BitFuse`, `BitChordWidget` → `BitFuseWidget`,
  with `CFBundleExecutable` updated to match

## What it does not change

- No Swift, Rust or Kotlin source was rebuilt — the app logic is upstream's
- Text that lives inside the binaries rather than a string table still reads
  `BitChord` where upstream hardcoded it
- The Discord Social SDK framework is still inside the bundle, but the app has
  no URL scheme for its callback

## Install

Any tool that re-signs an IPA works: Sideloadly, AltStore/SideStore, Feather,
TrollStore (iOS 18 builds are not supported by TrollStore), or a paid developer
certificate through Xcode. The device must be able to trust the signing
certificate.

A free Apple ID certificate expires after 7 days and permits 3 apps. Because the
signature is the installer's, the app-group entitlement upstream uses for its
widget is not present unless the signing profile carries it — the widget then
has no shared container.

## License

GPL-3.0, inherited from BitChord. Upstream source:
<https://github.com/flyingsquirrel0419/BitChord>. Rebrand script and release
notes: this folder.
