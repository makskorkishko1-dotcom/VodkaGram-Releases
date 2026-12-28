# VodkaGram 1.2.0 — corresponding Android source

VodkaGram is an independent unofficial client for the Telegram API, based on [Cherrygram](https://github.com/arsLan4k1390/Cherrygram) and Telegram for Android. It has its own name, icon and modified UI. Neither Telegram nor Cherrygram authors endorse this fork. Source licensing: [GPLv3-or-later](LICENSE), [Cherrygram additional terms](ADDITIONAL_TERMS.md), and [third-party notices](THIRD_PARTY_NOTICES.md). No APK, user account, API hash, owner signing key or private repository history is included in these sources.

The source configuration targets **VodkaGram 1.2.0 / versionCode 74370 / com.vodkagram.client / nondebug afatStandalone / arm64-v8a**. The manifest documents source identity, not evidence on its own that any APK was built or tested. Compare actual APK metadata, certificate, artifact checksum and release test results separately.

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
- Ordinary Video and Video Messages have independent controls. Ordinary video uses stable CameraX modes: 30 FPS and 60 FPS only where actual camera streams and hardware encoder support the selected mode. The experimental direct Camera2 120 FPS path was removed after device feedback; this does not change display refresh rate. UHD may be limited to 30 FPS. No 8K mode or upscaled frames are claimed.
- Public release update check uses exact official VodkaGram-Releases latest release and its verification report, is manual or opt-in foreground auto-check, and requires explicit download/install. Checksums and the actual APK signer/package/version are verified before the Android installer. Debug/test builds have no public updater. See privacy details above.

Physical device validation of the new behavior is separate from the source manifest verification.

## Public release assets

This 1.2.0/74370 snapshot corresponds to an owner-approved public ARM64 release candidate, pending exact private signed APK, verification report, certificate, APK SHA-256, source-manifest SHA-256 and verified corresponding-source archive. Existing v1.1.0 and v1.0.1 public releases remain intact. Test or unverified artifacts are not valid public updates.

## Changes in 74270

- Independent, visibly separated ordinary video and video-message controls with concise resolution/FPS labels and actual camera/encoder/session-supported modes only. Video-message source quality and encoded output resolution are distinct. A 120 FPS mode is not advertised where the actual recording pipeline does not support it; the camera capability report explains the relevant limits.
- About update controls share the project card style and animate the native switch directly, without a complete list rebuild. The existing security, network, manual download and installer policies are unchanged.
- Android versionCode 74270 is higher than 74260, preserving the same package. APK signature continuity is verified independently from this source.

## Previous private candidate 74280

- VersionName 1.0.2 and versionCode 74280 (above 74270); same com.vodkagram.client package, owner certificate and non-debug ARM64 standalone release capability. The private build separately verifies actual metadata, signer, public updater capability and source manifest identity. This source identity does not claim successful Android compilation or device tests. No publication action is authorized for this candidate.

## Previous private candidate 74290

- VersionName 1.0.3 and versionCode 74290 (above 74280); same com.vodkagram.client package, owner certificate and non-debug ARM64 standalone release capability. The private build separately verifies actual metadata, signer, public updater capability and source manifest identity. This source identity does not claim successful Android compilation or device tests. No publication action is authorized for this candidate.

- Experimental ordinary chat attachment modes: select genuine FHD/120 only if the active rear camera advertises the exact constrained stream and fixed 120 FPS with a supported named hardware surface encoder; UHD/60 only with a genuine regular 4K stream and fixed 60 FPS. Camera2 uses a purpose-owned preview surface, real microphone AAC, real-time playback timestamps, and checks actual captured and encoded samples, duration, and audio before delivery. The device may decline either mode; no new 4K/120 or 240 FPS mode is introduced. Existing CameraX path, stories and video messages are preserved. On-device recording and downstream Telegram compression remain separate validation tasks; no new account data or telemetry.

## Previous private candidate 74300

- VersionName 1.0.4 and versionCode 74300 (above 74290); same com.vodkagram.client package, owner certificate and non-debug ARM64 standalone variant. The private build verifies actual metadata, signer, public updater capability and exact source-manifest identity. Public 1.0.1 is unchanged. No publication authorization or device-test claim.

- Optional 640p HD+ video notes target up to 2 Mbit/s with explicit 40-second duration, 11 MiB soft / 12 MiB hard limits. Existing HD 640 remains at 1.35 Mbit/s for up to 60 seconds; unsupported camera/encoder modes fall back safely. Source tests do not establish actual on-device quality or Telegram acceptance.
- VodkaGram-local developer mark uses a separate profile visual (no Telegram verification mutation), actual collectible gift public owner profile navigation where accessible, and focused glass styling/animation changes. Existing app identity, accessibility, account permissions, privacy and normal service semantics are retained.

## Previous private candidate 74310

- VersionName 1.0.5 and versionCode 74310 (above 74300); same package, owner certificate and non-debug ARM64 standalone release variant. No public-release authorization. Source identity and disposable fixtures do not prove device performance.

- Independent ordinary-video resolution and FPS controls. Fresh Auto FPS selects highest genuine supported rate up to 60; past explicit preferences remain manual. 1920×1440 4:3 native mode (portrait orientation metadata 1440×1920) is admitted only after actual stream, hardware encoder and session checks; unsupported quality/rate falls back to genuine supported mode. 4K60 on the S25 Ultra is not established. Video-circle controls and limits are unchanged.
- Developer badge: locally labeled EN/RU accessible/tappable client visual, no change to Telegram verification. Collectible owner name/emoji-only/row taps use the existing visible peer and valid access hash or legitimate exact collectible refresh; hidden/name/address-only owners remain unlinked. Both profile collectible styles use fixed tappable accessible slots anchored around the avatar instead of orbital motion. Detail table and controls use the optional rounded glass enhancement, retaining original actions/info and legacy ordinary style when disabled.
- Profile music pulse in the existing default Cherrygram-style profile derives a subtle halo from actual decoder bass/transient signal, not synthetic beat; no new permission, captured user audio, data export or GIF animation. Safe visibility, pause, mute, detach and LiteMode gates. Physical device camera mode/cadence, visual feel, tappability and pulse sync require testing.

## Previous private candidate 74320

- VersionName 1.0.6 and versionCode 74320 (above 74310); same package, owner certificate, non-debug ARM64 standalone release variant and actual source-manifest verification. No authorization for public publication; devices require separate testing.

- Profile collectible appearance returns to the original floating Cherrygram shapes, glow and layers with randomized nonoverlapping anchors selected once per profile instance, without orbit/drag/beat motion. The custom profile-music pulse introduced in 1.0.5 is reverted to the original music behavior. The collectible owner link transitions only after the actual sheet closes, preserving legitimate visible/access-hash/identity checks and navigation back stack.
- Profile Chat fast return is scoped to the same dialog/topic/account; no global close before authentication succeeds. Ordinary transitions can begin on the next frame, with hardware layer only under permitted performance/LiteMode, and restore original layer on cleanup. Rounded optional static profile sound menu and shared menu corners keep explicit radii and ordinary styling when disabled, without forcing extra blur. The redundant ellipsis Info entry is removed, actual Info section retained.
- Emoji panel navigation, the birthday date dialog (optional year, save/delete), connected-device session cards, and poll vote capsule/ripple controls use refined rounded glass styling only where existing global preference and performance gates allow. Exact baseline camera modes, hardware limits, user privacy, notification controls and original actions remain unchanged. Physical device visual, smoothness and touch validation remain pending.

## Previous private candidate 74330

- VersionName 1.0.7 and versionCode 74330 (above 74320); same package, owner certificate, non-debug ARM64 standalone release variant and actual corresponding source identity. No public-release authorization. The established credential-free dependency-download cache remains unchanged; native compiler caching is not enabled.

- NFT-only profile visual update: natural collectible anchors with non-overlap/bounds, opening reveal animation, temporary individual drag and spring return. NFT-specific root gesture bridge preserves other scrolling/zoom/navigation and uses safe viewport and label exclusions. The original gift data, ownership, pinning and access checks are unchanged. If a safe angular placement is infeasible, the avatar decoration shows only the safely placeable subset; all actual gifts remain visible in the gifts tab. Physical gesture and visual validation remain pending.

## Previous private source candidate 74340

- VersionName 1.0.8 and versionCode 74340 (above 74330); same package/certificate/variant. Source-only preparation, no CI/build or public release authorized.
- Restore exact original pinned Cherrygram NFT bubble renderer and physics, including orbit, drag, spring/inertia, collision, touch, profile scrolling/zoom and natural avatar positioning. Remove previous custom static layout and root touch bridge. Preserve unrelated VodkaGram gift detail/owner, profile, camera, privacy and updater behavior. Physical visual testing remains pending.

## Public release candidate 74350

- VersionName 1.1.0, versionCode 74350 (above 74340), same package, owner certificate and non-debug ARM64 standalone release variant. Exact APK/manifest/source verification is required before publication; source identity and offline tests do not prove battery saving, device visuals or physical camera compatibility.
- Remove bottom-folder placement and keep standard top folder tabs without deleting folders or changing entitlement checks. Remove icon pack setting row from Appearance only; other icon routes/data retained. Bounded lifecycle/rendering improvements preserve the maximum glass effect, original profile NFT bubbles/music and unaffected Telegram functions.

## Previous private candidate 74360

- VersionName 1.1.1 and versionCode 74360 (above 74350); same package, owner certificate and nondebug ARM64 standalone variant. Private candidate only, not publication authorization.
- Existing update/changelog presentation uses a bottom sheet with rounded optional glass, normal fallback, version and changelog, user-requested download and accurate progress. Existing network endpoints, release and APK verification, certificate, installation permission and system confirmation behavior remain unchanged. Source-level checks do not establish physical device visuals or successful APK compilation.
- Authored changelog notes can use the headings `## Интерфейс`, `## Новые функции`, `## Исправления`, and `## Оптимизация`. Include only sections with text; old plain notes stay in a neutral card. This is a formatting convention for a future separately approved release, not a claim that version 1.1.1 is available through the public updater.

## Current public release candidate 74370

- VersionName 1.2.0 and versionCode 74370 (above 74360); same package, owner certificate and nondebug ARM64 standalone variant. Application source remains exactly the reviewed 1.1.1 version except version metadata, including updater/changelog behavior. Relative to public 1.1.0 this brings the reviewed rounded bottom sheet, structured changelog cards and coherent progress styling, with existing network/verification/install behavior preserved. Publication requires exact candidate artifact and separate release verification. Source checks are not device performance or successful APK compilation evidence.
