---
name: liquid-glass-modernization
description: Modernize an existing iOS, iPadOS or macOS app to Apple's native Liquid Glass design on the OS 27 SDKs, using system components instead of look-alikes. Covers SDK research, build and launch fixes, a ranked screen audit, implementation and screenshot proof. Use when asked to adopt Liquid Glass, update or redesign an app for iOS 27, iPadOS 27, macOS 27 or iPhone Duo, remove UIDesignRequiresCompatibility, replace custom bars, blurs or gradients with system toolbars and tab bars, or fix scroll edge effects, safeAreaBar, or content hidden behind bars or the keyboard. Also use when the user only says their app looks dated or broken on the new iOS. Not for glass effects in web, CSS, Android or Flutter UI, or for creating a new app from scratch.
---

# Liquid Glass modernization

Move an app to Apple's native Liquid Glass design for the OS 27 releases (iOS and iPadOS 27, and macOS 27 if the app ships there). Follow Apple's guidance and use system components, not a look-alike.

**Visual gold standard.** Follow a line of content as it scrolls. It should pass beneath the floating controls at both edges and remain visible in the gaps between groups. Let the system refract the backdrop and protect legibility at the edges. Keep the reading surface clear and the first and last items fully reachable.

Work through the seven steps in order. Steps 1 to 3 change no UI code. There are two stops where the user decides: after the audit (step 3) and before anything ships (step 7).

**Scale to the request.** For a whole app, do everything. For one screen or one bug, apply each step to that screen only, keep the research to the APIs involved, and skip the audit stop unless the fix turns out to need a wider change. The shipping stop always applies.

**Treat names and facts as leads.** The references here were checked against Xcode 27.3 (27C47) and Apple's docs on 2026-12-19. SDKs and docs move, and even Apple's own material disagrees in places, so confirm each API in the installed SDK before relying on it.

| File | Use it for |
| --- | --- |
| [references/sources.md](references/sources.md) | Apple pages to read, how to fetch them, known disagreements (step 1) |
| [references/sdk-27-baseline.md](references/sdk-27-baseline.md) | Build, launch and behavior changes in the 27 SDKs (step 2) |
| [Visual gold standard](references/visual-gold-standard.md) | Two native screenshots and checks for both edges (steps 3, 4 and 6) |
| [references/api-catalog.md](references/api-catalog.md) | System replacements for hand-built UI, with availability (steps 3 and 4) |
| `scripts/sdk_lookup.py NAME...` | Print an API's declaration and availability from the installed SDK. `--sdk macosx` for macOS |
| `scripts/audit_scan.py PROJECT_DIR` | List code that often blocks native Liquid Glass (read-only) |
| `scripts/capture_variants.sh UDID DIR NAME` | Screenshot the current screen in light, dark, increased contrast and largest text |

Script paths are relative to this skill's folder, not the app's. Run the `.py` files with `python3` (standard library only) and the `.sh` file with `bash`.

## Toolchain check

Run `sw_vers`, `xcodebuild -version` and `xcodebuild -showsdks` first. Build with the newest release Xcode and its SDK, and look up what that is instead of assuming 27.3. Never ship from a beta or RC toolchain. If the machine can't run the required Xcode, stop and tell the user.

## 1. Research before touching code

Read sources in this order of authority. [references/sources.md](references/sources.md) has the list and the fetch method.

1. **The SDK itself.** It has the final word on whether an API exists, its signature and its availability. Use `scripts/sdk_lookup.py`, or read the `.swiftinterface` files and UIKit or AppKit headers directly.
2. **Apple's agent skills bundled with Xcode.** If `swiftui-specialist`, `swiftui-whats-new-27` and `app-resizability` aren't already available to you, export them with `xcrun agent skills export --output-dir <dir>`. If that fails, say so.
3. **Apple's documentation**: Adopting Liquid Glass, the HIG, the SwiftUI and UIKit updates pages, release notes including Known Issues, and the tech notes.
4. **Apple engineers' answers on the Developer Forums.** Useful, but below the docs.

Third-party articles are leads only. If Apple's pages can't be fetched, say so and use another official source.

Rules for API names:

- If an API isn't in the SDK, don't guess its signature or invent a substitute. Report it and propose an alternative that exists.
- Record the exact availability of every API you use, down to the point release. Some arrived in 27.1, and some are available earlier on macOS.

**Deliver:** a short list of the rules you'll apply, each with a brief quote and a link to its Apple source.

## 2. Fix the baseline before any UI work

Report the Xcode version, the SDK versions and each target's deployment target, then follow [references/sdk-27-baseline.md](references/sdk-27-baseline.md). It covers the scene life cycle, the compatibility key, launch screens, resizing, `@State`, `ContentBuilder` and other behavior changes. Confirm the app builds and launches before going on, because a UI change on a broken baseline can't be judged.

**Deployment target 27.x:** use APIs available at or below the target directly, with no `#available` checks, and remove compatibility code that only served older systems. Still gate anything introduced in a later point release than the target, such as a 27.1 API when the target is 27.0.

**Deployment target below 27:** list which OS 27 features need a fallback and ask the user whether to raise the target. Never raise it on your own: it drops users. Liquid Glass also renders on OS 26, so the lowest supported OS needs its own test pass.

## 3. Audit every screen before editing

Run `scripts/audit_scan.py` for leads, then go through the app screen by screen. The scan can't see layout, dynamic code or dependency UI. Capture the "before" screenshots now (see step 6), because they can't be recreated after editing.

Cover every size the app runs at. On iOS 27, iPhone apps are resizable in iPhone Mirroring and on iPad, so check narrow and wide widths.

For each screen, list:

- Which bars and controls are system components and which are custom-built.
- Where content passes beneath each bar, where it stops and what shows through the gaps. Compare the before captures with the [visual gold standard](references/visual-gold-standard.md).
- Any custom background, gradient, blur, dimming, divider or fixed margin that imitates a bar or its edge effect.
- Any explicit scroll edge effect style, and why it is set.
- Any UIKit view (`UIScrollView`, `UITextView`, `WKWebView` or third-party) that SwiftUI insets won't reach.
- How search is presented. Tab-bar apps use `Tab(role: .search)`; split-view apps use the sidebar or toolbar.
- Hand-built UI that a system component should replace. See [references/api-catalog.md](references/api-catalog.md).
- If the app supports iPhone Duo: the vertical bar, arrangement views, reserved regions and hinge handling.

Rank the findings by how far each is from native.

**Stop.** Show the user the ranked audit and your plan. Wait for their go-ahead, and for the deployment-target answer if it is still open, before step 4. If they already told you to run without stopping, report the audit and continue, but never assume the answer on the deployment target.

## 4. Build with system components

Prefer, in this order:

1. System toolbars, navigation bars and tab bars.
2. `safeAreaBar` for custom bars in SwiftUI. `safeAreaInset` doesn't extend the scroll edge effect.
3. For UIKit content, let the scroll view receive real insets (`adjustedContentInset`) and register custom bars with `UIScrollEdgeElementContainerInteraction`.

Rules:

- Extend the scroll view to the edges of its screen or pane. Use insets to keep the first and last items reachable. Preserve open space between separate control groups, including around a bottom composer.
- Leave the edge effect at its automatic style. It changed substantially in iOS 27, and an explicit `.soft` written for iOS 26 is often what makes an app look wrong. Set a style only for a reason you can name, and record the reason.
- Glass belongs on controls and navigation, never on content. Use standard materials in the content layer.
- Never hand-draw a fade, dim or fixed margin behind a bar.
- Remove the imitation when you add the system component. Leaving both stacks two effects.
- If a dependency blocks the native approach, stop, explain, and propose options before working around it.

Change one screen at a time, and build after each.

## 5. Keep content usable

- Content can pass behind a bar mid-scroll. At the start and end, the first and last lines must each scroll fully into view. Keep the active text cursor, prompts and editing actions clear of bars and the keyboard.
- Actions that were reachable while typing stay reachable. On iPhone, `.bottomBar` toolbar items sit behind the keyboard, so put those actions in the top bar, a `safeAreaBar` or the `.keyboard` placement.
- Never lose unsaved edits. Before and after the change, type something and dismiss the screen every way a person can, including by swiping.
- Keep focus, find, undo, selection, Writing Tools and VoiceOver working.
- Check Reduce Transparency, Reduce Motion and Increase Contrast.

## 6. Prove it on screen

Use simulators on the current release runtime: an iPhone, an iPad, an iPhone Duo if the app supports it, and the lowest OS the app supports. If a runtime isn't installed, ask before downloading it, or report that OS as unverified.

Capture before and after screenshots of each changed screen:

- At rest
- At two nearby scroll positions with recognizable content moving beneath the controls at each applicable edge
- At the end of the content
- With the keyboard up
- In dark mode, and at the largest accessibility text size
- At a narrow and a wide window size

Put the app in each state, then run `scripts/capture_variants.sh`. Address simulators by UDID, because `booted` is ambiguous when more than one is running. The script doesn't cover window sizes, Reduce Transparency or Reduce Motion, so set those yourself and report any you couldn't.

Put the screenshots in one folder, named by screen, device and state so each before and after sort together. Open matched pairs and use the [visual gold standard](references/visual-gold-standard.md) to check each edge. Fix and recapture any regressions.

Then run the project's full QC and UI test suites, on OS 27 and on the lowest supported OS.

## 7. Stop before shipping

Report:

- What changed, by screen.
- Which screenshot pairs show each relevant edge and where the result still falls short of the gold standard.
- What you verified, and how.
- What you couldn't verify, and why.
- Every API or fact you couldn't find or confirm, with what you used instead.
- Any Apple bug you hit or worked around, with its release-notes entry or forum thread.

Don't bump the version, commit to the main branch, push, upload or release until the user says so.
