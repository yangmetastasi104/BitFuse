# Building the BitFuse iOS IPA

The release IPA is produced entirely on GitHub Actions from
`yangmetastasi104/BitChord`, a fork of the GPL-3.0 BitChord iOS project. No Mac
is required locally.

## Provenance

| | |
|---|---|
| Release | BitFuse 1.9.2 (build 37) |
| Source commit | `9e91c947040f7bcff49d1b40425bbdf2289b76e3` |
| CI run | [50408565974](https://github.com/yangmetastasi104/BitChord/actions/runs/50408565974) |
| Runner | `macos-26` (GitHub-hosted, arm64) |
| Xcode | 26.6 |
| Artifact | `BitFuse-1.9.2-build37-ios-unsigned.ipa` |
| SHA-256 | `77b43348830a6a4c15353fe53072486cb0d276e1359eedacd3484f8bae93153e` |

## What the workflow builds

`.github/workflows/release.yml` (workflow **Release iOS**, `workflow_dispatch`):

1. `scripts/build-native-core.sh` — builds the Rust `native-core` static
   library for `aarch64-apple-darwin` and `aarch64-apple-ios`, runs the
   in-crate UniFFI bindgen, assembles `NativeCoreFFI.xcframework`, and writes
   `AppleApp/Generated/NativeCore.swift`.
2. `CONFIG=release scripts/build-shared-framework.sh` — Gradle/Kotlin Native
   builds `BitFuseShared.xcframework` for `iosArm64`, `iosSimulatorArm64` and
   `macosArm64`.
3. `xcodegen generate --spec project.yml` — regenerates
   `AppleApp/BitFuse.xcodeproj` from the spec.
4. `BITFUSE_BUILD_REVISION=<sha> scripts/package-ios-ipa.sh 1.9.2 --output-dir build/release`
   — `xcodebuild archive` with signing disabled, strips provisioning profiles,
   zips `Payload/BitFuse.app`, verifies the archive layout and that the app is
   unsigned.
5. `scripts/prepare-ios-release.py` — validates the IPA (`com.music.bitfuse`,
   version 1.9.2, build 37), writes `release.json`, `SHA256.txt` and
   `INSTALL.md`.

The job uploads the whole `build/release/` directory as the
`BitFuse-iOS-1.9.2` artifact. `mode=build` stops before creating a GitHub
release, so the IPA is published manually on the BitFuse repository.

## Local reproduction

The same steps run on any macOS machine with Xcode, Rust, JDK 21, XcodeGen,
CMake and a C toolchain:

```bash
rustup target add aarch64-apple-darwin aarch64-apple-ios
NATIVE_TARGETS="aarch64-apple-darwin aarch64-apple-ios" scripts/build-native-core.sh
CONFIG=release scripts/build-shared-framework.sh
(cd AppleApp && xcodegen generate --spec project.yml)
BITFUSE_BUILD_REVISION="$(git rev-parse --short=12 HEAD)" \
  scripts/package-ios-ipa.sh 1.9.2 --output-dir build/release
python3 scripts/prepare-ios-release.py --version 1.9.2 --output-dir build/release
```

## Toolchain constraint

Upstream's workflow selects `runs-on: xcode-27` and
`/Applications/Xcode_27*.app`. That runner label was not available on this
account, so the fork builds on `macos-26` with Xcode 26.6 and guards the two
iOS 27-only integrations:

- `NowPlayingController.swift` — `import NowPlaying` and every
  `ModernNowPlaying` / `ModernNowPlayingSession` branch are inside
  `#if canImport(NowPlaying)`. Without the framework the controller uses the
  MediaPlayer path.
- `MusicUnderstandingAnalyzer.swift` — `isAvailable` requires
  `canImport(MusicUnderstanding)` before its iOS 27 availability check, and
  the analysis body is already `#if canImport(MusicUnderstanding)`.
- `AppleApp/project.yml` — no `MusicUnderstanding.framework` link dependency.

On an Xcode 27 runner the same source compiles the iOS 27 paths back in.
