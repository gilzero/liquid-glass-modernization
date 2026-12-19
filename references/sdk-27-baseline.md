# SDK 27 baseline

Changes that apply when an app is built with the 27 SDKs. Fix these before any UI work, then confirm the app builds and launches. Checked against Xcode 27.3 on 2026-12-19; page paths are in [sources.md](sources.md).

## Contents

- [Uploads and platforms](#uploads-and-platforms)
- [Launch failures](#launch-failures)
- [Info.plist keys](#infoplist-keys)
- [@State is a macro](#state-is-a-macro)
- [ContentBuilder](#contentbuilder)
- [Behavior changes to check](#behavior-changes-to-check)
- [macOS](#macos)

## Uploads and platforms

- From April 2027, App Store Connect requires the 27 SDKs, and iOS and iPadOS apps must "target iOS 15 or later". A deployment target below 27 is therefore normal. [Submitting](https://developer.apple.com/app-store/submitting/)
- Xcode 27.3 requires macOS Tahoe 26.6 or later. Xcode 27 installs only on Apple silicon.

## Launch failures

**Scene-based life cycle** (UIKit apps and UIKit-hosted SwiftUI). "Apps built with the latest SDK must adopt the scene-based life cycle or they fail to launch." (iOS 27 release notes.) Only the life cycle is required; multiple scenes are optional. Follow TN3187 and check:

- The `UIApplicationSceneManifest` entry in Info.plist, or `application(_:configurationForConnecting:options:)`.
- App delegate callbacks that must move to the scene delegate: became active, will resign active, entered background, will enter foreground.
- URL opening, user activities and state restoration.
- Third-party SDKs that hook the app delegate, or that read `UIApplication.shared.keyWindow` or `windows`.

**Hidden selected tab.** With the 27 SDK, `TabView` "might crash when its selection is set to a hidden or otherwise unavailable tab." Check tabs that are conditional on sign-in, entitlement or device.

## Info.plist keys

- **`UIDesignRequiresCompatibility`: remove it entirely.** Builds with the 27 SDK ignore it. Don't keep it for older systems: a developer reports a launch crash on iOS 26 when the key is present in a 27-SDK build (forum thread 858194, no Apple confirmation).
- **Launch screen: required.** An upload built with the iOS 27 SDK is rejected with `ITMS-90870` unless Info.plist has `UILaunchScreen`, `UILaunchScreens`, `UILaunchStoryboardName` or `UILaunchStoryboards` (TN3208).
- **`UIRequiresFullScreen`: no longer opts out of resizing** with the 27 SDK. The scene resizes in discrete steps instead (TN3192). Deleting the key makes the app resize continuously at once, so fix the layouts first and tell the user before removing it.

## @State is a macro

TN3211 covers the build errors. A class held in `@State` is now created once per view lifetime instead of on every view init. Check for:

- Code that relied on the initializer running repeatedly.
- Side effects in initializers, such as timers, observers and network calls.
- Views that assign to `@State` in `init`. Initialize all other stored properties first. If the property also has an inline default, the value assigned in `init` is discarded, so remove the default. Reordering alone doesn't fix that case.
- Another property wrapper composed with `@State`, which no longer compiles.
- Extensions that call the synthesized private memberwise initializer. Define it explicitly.

The new runtime behavior "back-deploys to iOS 17 aligned OSes". On anything older, initializers still run repeatedly.

## ContentBuilder

Xcode 27 unifies `ViewBuilder`, `ToolbarContentBuilder`, `CommandsBuilder` and similar builders under `@ContentBuilder`. In the SDK it is a typealias of `ViewBuilder`, so it has no new availability requirement. Typical errors and TN3211's fixes:

| Error | Fix |
| --- | --- |
| `ambiguous use of 'opacity'` or `'blendMode'` in `background` or `overlay` | Use the closure form: `.overlay { … }` |
| `ambiguous use of '<member>'` | Qualify the type, such as `SwiftUI.Color.clear` |
| `TupleContent` can't convert to `TupleView` | Use `some View`, or `TupleContent`. TN3211 says that needs a 27 target, but the 27.3 SDK declares it from 26.0 and it compiles there. Below that, build the `TupleView` explicitly |
| `EmptyMapContent` must conform to `View` | Put `EmptyContent()` or `EmptyView()` in the empty branch |
| Type-check timeout in a branching `Chart`, with a target below 27 | Move the branches to an `@ChartContentBuilder` function |

Migrate custom builders and container initializers where TN3211 says to.

## Behavior changes to check

Read the release notes for anything else that touches the app. These are easy to miss:

- **Default layout margins.** On iOS 27.1 and later, "the default layout margins for a `UIView` are zero" (27.2 release notes). Set `preservesSuperviewLayoutMargins` to inherit the view controller's margins.
- **Tab selection delegate.** Check whether `tabBarController(_:shouldSelect:)` is still called for a SwiftUI `TabView`. Developers report it isn't on iOS 27 (forum thread 831295). If so, move to `tabBarController(_:shouldSelectTab:)`, available from iOS 18.
- **Sheets and popovers** reset `controlSize`, `buttonSizing`, `buttonRepeatBehavior`, `menuIndicatorVisibility` and `ButtonBorderShape` to defaults instead of inheriting them.
- **Centered search** shows the scope bar inline beside the field instead of below it.
- **External displays.** The system no longer offers `windowExternalDisplayNonInteractive` scenes automatically. Register a scene accessory instead.
- **`.soft` edge effect with `safeAreaBar`.** An app built with the 26 SDK shows a fully transparent edge on iOS 27.0 to 27.2. Fixed in 27.3.

## macOS

- macOS 27 runs only on Apple silicon; macOS 26 is the last release for Intel Macs. Flag this if the app supports Intel.
- Intel-only apps will no longer run on macOS 28.
