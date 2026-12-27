# VodkaGram 1.0.1 — corresponding Android source

VodkaGram is an independent unofficial client for the Telegram API, based on [Cherrygram](https://github.com/arsLan4k1390/Cherrygram) and Telegram for Android. It has its own name, icon and modified UI. Neither Telegram nor Cherrygram authors endorse this fork. Source licensing: [GPLv3-or-later](LICENSE), [Cherrygram additional terms](ADDITIONAL_TERMS.md), and [third-party notices](THIRD_PARTY_NOTICES.md). No APK, user account, API hash, owner signing key or private repository history is included in these sources.

The source configuration targets **VodkaGram 1.0.1 / versionCode 74270 / com.vodkagram.client / nondebug afatStandalone / arm64-v8a**. The manifest documents source identity, not evidence on its own that any APK was built or tested. Compare actual APK metadata, certificate, artifact checksum and release test results separately.

## Verify and prepare

Extract the archive to a new directory on Linux/WSL, verify it using `python3 tools/verify_public_source.py .`. `SOURCE_MANIFEST.json` enumerates exact source files, modes, safe relative links, pinned recursive dependencies, exclusions, approved license/font assets and fixed source documentation. Its SHA-256 is the build source identity, without private Git history. The two upstream-only TC39 test suites with explicit `update=none` are omitted; their pins and optional fetch commands (run in a separately initialized pinned upstream Git checkout) are recorded. Original upstream test/example key containers are excluded individually, and three original iOS benchmark vendor links remain dangling. Android production input materialization is checked separately from all upstream tests. Rebuild reproducibility and device behavior depend on actual toolchain/hardware and have to be verified, not assumed.

JDK 17, SDK/Build Tools 36, NDK 27.2.12479018, CMake 3.22.1, checked Gradle wrapper and enough local disk are required. For a source archive, use the verified manifest hash rather than a private commit hash:

```sh
SOURCE_ID=$(sha256sum SOURCE_MANIFEST.json | cut -d ' ' -f 1)
cd android
bash gradlew --no-daemon --no-parallel --max-workers=1 -PVG_SOURCE_COMMIT="$SOURCE_ID" -PVG_ARM64_ONLY=true -PVG_WITH_FIREBASE=false -PVG_PUBLIC_UPDATER=true -PVG_CI_LOW_RESOURCE=true :TMessagesProj_AppStandalone:assembleAfatStandalone
```

This uses the same resource-constrained release build configuration (limited native scheduling and debug-symbol resource usage); release optimization and ordinary app functionality are kept. No bit-for-bit APK reproducibility is asserted. Without personal build configuration this is a no-login local development candidate, not a functional signed release. For an operational client, provide your own Telegram API configuration through the documented local build environment `VG_API_ID` and `VG_API_HASH` ([Telegram API tools](https://core.telegram.org/api/obtaining_api_id)). A functional APK necessarily embeds the application's API configuration; it may be extracted. Do not put values in Git, shell history, public logs or the source archive. An APK requires an independently owner-controlled signing key; the app build accepts local environment configuration `VG_KEYSTORE`, `VG_STORE_PASSWORD`, `VG_KEY_ALIAS`, `VG_KEY_PASSWORD`. Never include owner secrets in the source tree or send them to others. See [Android app signing](https://developer.android.com/studio/publish/app-signing). The official native sources and prebuild scripts are kept at pinned revisions; native prebuild rebuilding is a separate operation documented in the upstream tree.

## Privacy and behavior

See [PRIVACY.md](PRIVACY.md) and [Telegram API Terms](https://core.telegram.org/api/terms). Official Telegram sponsored messages remain supported. The former external Gemini integration is disabled; native Telegram translation, transcription, and voice functions remain available subject to Telegram/device support. VodkaGram's independent name does not imply an independent messaging server: it uses the Telegram API. Device-specific camera modes, FPS, network performance and notifications vary; release notes must distinguish verified behavior and limits. This corresponding-source archive does not distribute user sessions or private build artifacts.

The public updater is an explicit standalone release build capability (`VG_PUBLIC_UPDATER=true`); debug, test and ordinary local builds leave it off.

## Changes in 74260

- VodkaGram bottle artwork in local demonstration/profile branding; actual user/channel media and upstream credits are retained. Credits are visible in Licenses and authors.
- Optional bottom folders use the existing native Telegram folder tabs in the normal phone chat list. Default remains top; tablets, pickers and unsupported layouts keep top tabs. No donor identity or Telegram Premium limits are bypassed.
- Ordinary Video and Video Messages have independent camera controls. Ordinary 120 FPS is selectable only when real camera stream/profile, encoder and supported recording session allow it (including constrained high-speed where supported). Actual frame rate depends on the phone; no 8K mode or upscaled frames are claimed.
- Public release update check uses exact official VodkaGram-Releases latest release and its verification report, is manual or opt-in foreground auto-check, and requires explicit download/install. Checksums and the actual APK signer/package/version are verified before the Android installer. Debug/test builds have no public updater. See privacy details above.

Physical device validation of the new behavior is separate from the source manifest verification.

## Public release assets

For the official public `v1.0.1` release, attach the non-debug `VodkaGram-1.0.1-arm64.apk`, matching `release-verification.json` (including exact certificate, APK SHA-256, source-manifest SHA-256 and `publicUpdaterEnabled: true`), and verified corresponding-source archive. A debug/test APK or a release without these exact assets is not a valid in-app update. The first release may be absent (GitHub 404); the updater does not download or install anything in that case.

## Changes in 74270

- Independent, visibly separated ordinary video and video-message controls with concise resolution/FPS labels and actual camera/encoder/session-supported modes only. Video-message source quality and encoded output resolution are distinct. A 120 FPS mode is not advertised where the actual recording pipeline does not support it; the camera capability report explains the relevant limits.
- About update controls share the project card style and animate the native switch directly, without a complete list rebuild. The existing security, network, manual download and installer policies are unchanged.
- Android versionCode 74270 is higher than 74260, preserving the same package. APK signature continuity is verified independently from this source.
