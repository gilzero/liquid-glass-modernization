# API catalog

System components that replace hand-built UI, with the names and availability in the iOS 27.3 and macOS 27.3 SDKs (Xcode 27.3, checked 2026-12-19). Confirm each one again with `scripts/sdk_lookup.py NAME` before using it: when a declaration and its enclosing type list different versions, the later version applies.

"27.0" without a platform means every Apple platform.

## Contents

- [Bars and scroll edges](#bars-and-scroll-edges)
- [Toolbars](#toolbars)
- [Bar minimization](#bar-minimization)
- [Tabs and search](#tabs-and-search)
- [Sheets, pickers and dialogs](#sheets-pickers-and-dialogs)
- [Custom glass, only when no system component fits](#custom-glass-only-when-no-system-component-fits)
- [iPhone Duo](#iphone-duo)

## Bars and scroll edges

| Instead of | Use | Availability |
| --- | --- | --- |
| A custom SwiftUI bar in `safeAreaInset`, an overlay or a `ZStack` | `safeAreaBar(edge:alignment:spacing:content:)`. It insets the safe area and "extends the edge effect of any scroll views affected" | 26.0 |
| A custom UIKit bar over a scroll view | `UIScrollEdgeElementContainerInteraction`: set `scrollView` and `edge`, then add it to the bar's container view | iOS 26.0 |
| A custom AppKit bar in a split view pane | `NSSplitViewItemAccessoryViewController` | macOS 26.0 |
| A hand-drawn fade, blur or dim behind a bar | Nothing. Remove it and let the automatic edge effect work | |
| An image stretched by hand under a sidebar or inspector | `backgroundExtensionEffect()`, `UIBackgroundExtensionView`, `NSBackgroundExtensionView` | 26.0 |

`scrollEdgeEffectStyle(_:for:)` and `scrollEdgeEffectHidden(_:for:)` exist from 26.0 (not visionOS). Leave the style automatic unless you can name the reason.

## Toolbars

| Instead of | Use | Availability |
| --- | --- | --- |
| A custom "…" menu in the bar | `ToolbarOverflowMenu { … }` inside `.toolbar`, or the `.toolbarOverflowMenu { … }` modifier | iOS 27.0, visionOS 27.0. Not macOS |
| Hiding items by hand when space is tight | `.visibilityPriority(.high)` or `.low` on toolbar content. UIKit: `UIBarButtonItem.visibilityPriority` | iOS 27.0, macOS 26.1 |
| Code that keeps one trailing item visible | `ToolbarItem(placement: .topBarPinnedTrailing)` | iOS 27.0, visionOS 27.0. Not macOS |
| Custom dividers or padding between groups | `ToolbarSpacer(.fixed)`. UIKit: `UIBarButtonItem.fixedSpace(_:)` | iOS 26.0, macOS 26.0 |

A "…" menu inside content, such as on a list row, is not a toolbar overflow menu. Leave it alone.

## Bar minimization

- SwiftUI navigation bars: `toolbarMinimizationBehavior(_:for:)`, with `.onScrollDown`, `.onScrollUp` or `.never` for `.navigationBar`. Companions are `toolbarMinimizationRestoration(_:for:)` and `toolbarMinimizationSafeAreaAdjustment(_:for:)`. Available from 27.0, but every value except `.automatic` is iOS only.
- `toolbarMinimizeBehavior` was the beta name. It is not in the SDK.
- UIKit: `UINavigationItem.navigationBarMinimization`, a `UIBarMinimization`, from iOS 27.0. It replaces `barMinimizeBehavior` and `barMinimizationSafeAreaAdjustment`.
- Tab bars: `tabBarMinimizeBehavior(_:)`, and the UIKit property of the same name, from 26.0. The scroll-driven values are iOS only.

Minimizing is a choice, not a requirement. It suits reading and browsing. Keep bars in place where people need the controls while scrolling, such as in an editor.

## Tabs and search

| Instead of | Use | Availability |
| --- | --- | --- |
| A custom search tab or a floating search button | `Tab(role: .search)`. UIKit: `UISearchTab`. On an iOS 27.3 iPhone simulator, selecting the tab showed no field until a pull-down or a second tap. Add `tabViewSearchActivation(.searchTabSelection)` (26.0) to open the field and keyboard at once | iOS 18.0 |
| A custom raised or colored action tab | `TabRole.prominent`. "Only one tab can receive the prominent treatment", and without one a search tab may get it. UIKit: `UITabBarController.prominentTabIdentifier` | 27.0; UIKit iOS 27.0 |
| A custom iPad sidebar that mirrors the tabs | `.tabViewStyle(.sidebarAdaptable)` | iOS 18.0, macOS 15.0 |
| A custom mini player above the tab bar | `tabViewBottomAccessory(content:)` | iOS 26.0 |

The HIG says to use a tab bar "to support navigation, not to provide actions", so check that a prominent tab is justified before adding one.

## Sheets, pickers and dialogs

| Instead of | Use | Availability |
| --- | --- | --- |
| A custom side panel over content, such as a map | `.presentationPlacement(.leading)` or `.trailing` on the sheet's content. UIKit: `UISheetPresentationController.preferredPlacement` | 27.0. Edge placements are iOS only |
| `.pickerStyle(.segmented)` used to switch views | `.pickerStyle(.tabs)`. It looks the same as segmented on iOS, but VoiceOver announces tabs. Keep `.segmented` for choosing a value | iOS 27.0, macOS 27.0 |
| A hand-built unsaved-changes prompt | On macOS, `dismissalConfirmationDialog(_:shouldPresent:actions:)`. On iOS, keep the existing guard, see the warning below | macOS 15.0; declared for iOS 27.0 |
| A custom background on a sheet or popover | Nothing. Remove it | |

**Warning: `dismissalConfirmationDialog` can lose people's edits on iOS.** Apple documents it for user-initiated dismissal on iOS, but in a minimal app on the iOS 27.3 simulator it never appeared on a sheet. Swiping down closed the sheet and dropped the text, wherever the modifier was placed. [A developer reports the same](https://developer.apple.com/forums/thread/841751). Keep `interactiveDismissDisabled(_:)` with a Close button that asks, and don't replace them until you have typed text, swiped the sheet down and seen the dialog.

## Custom glass, only when no system component fits

- Buttons: `.buttonStyle(.glass)` or `.glassProminent`. UIKit: `UIButton.Configuration.glass()`. From 26.0.
- Other controls: `glassEffect(_:in:)`, with neighbors grouped in a `GlassEffectContainer`. UIKit: `UIGlassEffect`. AppKit: `NSGlassEffectView`. From 26.0, not visionOS.
- Shapes that follow the container's corners: `ConcentricRectangle`, from 26.0.

Apple asks for restraint: "Limit these effects to the most important functional elements in your app." Don't put glass on glass.

## iPhone Duo

Everything here arrived in 27.1, so it needs a gate when the target is 27.0 or lower. Read the HIG page first, and use Apple's `app-resizability` skill for the layout work.

| Need | SwiftUI | UIKit |
| --- | --- | --- |
| Opt a view out of the vertical bar | `toolbarVerticalBehavior(.disabled)` | |
| Choose which items go on the vertical bar | `axisBehavior(_:)` on toolbar content | `UIBarButtonItem.axisBehavior` |
| Decide what compresses first | `toolbarVerticalCompressionBehavior(_:)` | |
| Place custom bars on the system's edge | `EnvironmentValues.toolbarVerticalEdge` | |
| Two related views that adapt to the fold | `ArrangementView` with `arrangementViewStyle(_:)` | `UIArrangementViewController` |
| Avoid the camera and the fold | `GeometryProxy.reservedRegions(kind:options:layoutDirectionBehavior:)` | `UIView.reservedRegions(kind:options:)` |
| React to the hinge | `onHingeChange(isEnabled:_:)` | `UIHingeInteraction` |

- Follow the system's vertical layout instead of opting out. The HIG asks for it because the outer display is wider and shorter than on other iPhones.
- Keep navigation containers outside arrangement views.
- Don't use hinge updates for layout. The UIKit headers say to use arrangement views or reserved regions instead.
