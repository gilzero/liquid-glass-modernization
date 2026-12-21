# Liquid Glass visual gold standard

**Follow the content through the controls.** In a scrolling pane, the page continues to the edges. Navigation and actions float above it. The open space between separate groups still belongs to the page.

## Look at both edges

These are two scroll positions in the same SwiftUI example on an iPhone 17 Pro simulator running iOS 27.3. The example uses sample travel notes, native glass and automatic scroll edge effects. Open both captures at full size when reviewing a screen.

| [Position A](images/glass-scroll-a.jpg) | [Position B, slightly farther down](images/glass-scroll-b.jpg) |
| --- | --- |
| <img src="images/glass-scroll-a.jpg" width="320" alt="Blue links pass beneath the menu, sun and message field."> | <img src="images/glass-scroll-b.jpg" width="320" alt="The links have moved up and paragraph text now passes under the same controls."> |

- **Top.** Follow the blue day-pass link in A. It crosses the menu and sun, stays clear in the gap and moves toward the status area in B. Look at the letters bending inside the circular controls in B.
- **Bottom.** Find the blue underline behind the message field in A. In B, “Find a table in the square” has moved above the composer. The bubble and down arrow float independently over the same page.
- **Middle.** The cards stay solid and easy to read. Reserve glass for navigation and controls. Keep related actions together and leave the space between independent groups open.

If present, also inspect `original.jpg` and `annotated.jpg` in `~/Library/Application Support/liquid-glass-modernization/gold-standard/`. The arrows point to the three top groups and the bottom composer. Use the clean original to judge the glass. Keep both private and use the bundled pair for shared reports.

## Compare a screen before and after

Use the same device, window size, content, appearance and text size for each before/after pair. Pick a recognizable line, image or row. Scroll a little and watch what changes behind each control. Repeat at the opposite edge. With a sidebar or split view, follow the relevant edge of each pane.

| Check | Pass | Investigate |
| --- | --- | --- |
| Content continuity | The same detail travels under the controls and through open gaps. | The page stops at a straight seam, a fixed spacer or a full-width backing behind separate groups. |
| Native material | The backdrop changes with the page. Refraction can be visible at curved edges. Icons and labels stay sharp. | A static blur, painted highlight or second layer of glass obscures the content. |
| Edge legibility | The system softens or obscures busy content where needed. Check the status area, navigation and bottom controls separately. | Text competes with the icons, or a custom fade stacks on the system effect. |
| Reachability | At the scroll limits, the first and last items can each be read and tapped in full. With the keyboard up, the caret and essential actions stay visible. | An item remains trapped behind a control, or editing requires dismissing the keyboard. |

Use the controls the screen needs. A single toolbar, a vertical bar or a static screen can have a different layout. Skip inapplicable checks. Keep the system's [automatic edge style](https://developer.apple.com/design/human-interface-guidelines/scroll-views) by default. Respect increased contrast and reduced transparency even when refraction disappears. Never paint a fade or distort text to match these pixels.

Report the visible result at each relevant edge with the paired filenames. Mark missing evidence as unverified. Check the source for native API use separately, since screenshots alone cannot establish how a surface was built.
