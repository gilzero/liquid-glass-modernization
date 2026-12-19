# Sources

Checked on 2026-12-19.

## Fetching Apple's pages

`developer.apple.com` documentation needs JavaScript in a browser. Fetch it as data:

- Markdown: `https://developer.apple.com/documentation/<path>.md` or `https://developer.apple.com/design/human-interface-guidelines/<page>.md`
- JSON: `https://developer.apple.com/tutorials/data/<path>.json`, where `<path>` starts with `documentation/` or `design/`

Check the HTTP status: a missing page returns 404 with an HTML body. Forum threads may return a bot check to `curl`; use a search tool or a browser for those.

## What to read

Paths are relative to `https://developer.apple.com/`.

| Topic | Path |
| --- | --- |
| Adopting Liquid Glass | `documentation/technologyoverviews/adopting-liquid-glass` |
| HIG: Materials | `design/human-interface-guidelines/materials` |
| HIG: Toolbars | `design/human-interface-guidelines/toolbars` |
| HIG: Scroll views (edge effects) | `design/human-interface-guidelines/scroll-views` |
| HIG: Search fields | `design/human-interface-guidelines/search-fields` |
| HIG: Tab bars | `design/human-interface-guidelines/tab-bars` |
| HIG: iPhone Duo, if supported | `design/human-interface-guidelines/designing-for-iphone-duo` |
| SwiftUI updates | `documentation/updates/swiftui` |
| UIKit updates | `documentation/updates/uikit` |
| iOS and iPadOS release notes index | `documentation/ios-ipados-release-notes` |
| iOS and iPadOS 27 release notes | `documentation/ios-ipados-release-notes/ios-ipados-27-release-notes` |
| Point releases | `documentation/ios-ipados-release-notes/ios-ipados-27_3-release-notes` (27_2, and later ones as they ship) |
| macOS 27 release notes | `documentation/macos-release-notes/macos-27-release-notes` |
| TN3187: scene-based life cycle | `documentation/technotes/tn3187-migrating-to-the-uikit-scene-based-life-cycle` |
| TN3211: State and ContentBuilder | `documentation/technotes/tn3211-resolving-swiftui-source-incompatibilities-for-state-and-contentbuilder` |
| TN3208: launch screen | `documentation/technotes/tn3208-preparing-your-apps-launch-screen-to-meet-app-store-requirements` |
| TN3192: UIRequiresFullScreen | `documentation/technotes/tn3192-migrating-your-app-from-the-deprecated-uirequiresfullscreen-key` |
| Upload requirements | `app-store/submitting/` (HTML only) |

Read every release-notes page from 27.0 through the current release, including Known Issues. The index listed no 27.1 page when checked; changes that arrived in 27.1 appear in the 27.2 notes and on the updates pages.

## Apple's bundled skills

`xcrun agent skills export --output-dir <dir>` worked with Xcode 27.3 and exported 15 skills. The relevant ones:

- `swiftui-specialist`: SwiftUI correctness and performance.
- `swiftui-whats-new-27`: new APIs and source breaks. Read its toolbar, `@State` and `ContentBuilder` references.
- `app-resizability`: resizable windows, safe areas, scene life cycle and iPhone Duo.
- `device-interaction`: driving a device through Xcode's MCP tools, if you have them.

## Known disagreements

Use the SDK's version of each, and recheck whether Apple has since fixed the page.

- **Bar minimization.** The bundled `swiftui-whats-new-27` skill still says `toolbarMinimizeBehavior`. That was the beta name. The SDK and the iOS 27 release notes have `toolbarMinimizationBehavior(_:for:)`: "This modifier replaces `toolbarMinimizeBehavior`."
- **UIDesignRequiresCompatibility.** The end of Adopting Liquid Glass still suggests this key for keeping the old look. The key's own page says: "The system ignores this key when you build for iOS 27 or later".
- **Scroll edge effect.** The automatic style looks harder on iOS 27 than on iOS 26, and some articles advise setting `.soft` to get the old look back. The HIG says: "Prefer the automatic scroll edge effect style."

## Useful forum threads

These are below the docs in authority. Only the first has a reply from an Apple engineer that bears on the advice here; the other two are developer reports.

- [834059](https://developer.apple.com/forums/thread/834059): a Frameworks Engineer says the edge effect changed drastically in iOS 27, and that apps which set `.soft` where automatic was more appropriate should move to automatic.
- [858194](https://developer.apple.com/forums/thread/858194): an app built with the 27.2 SDK crashes at launch on iOS 26.6 when `UIDesignRequiresCompatibility` is `YES`.
- [831295](https://developer.apple.com/forums/thread/831295): `tabBarController(_:shouldSelect:)` is no longer called for a SwiftUI `TabView` on iOS 27.
