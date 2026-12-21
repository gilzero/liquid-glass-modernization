# liquid-glass-modernization

An agent skill that moves an existing iOS, iPadOS or macOS app to Apple's native Liquid Glass design on the OS 27 SDKs. The agent researches the installed SDK, fixes the SDK 27 baseline, audits every screen, replaces look-alikes with system components, and proves the result with screenshots.

It follows the open `SKILL.md` format, so the same folder works in Claude Code, OpenAI Codex, Gemini CLI and Google Antigravity.

## Visual gold standard

Follow the blue links in [two native iPhone captures](references/visual-gold-standard.md). As the page scrolls, the links pass beneath the top controls and the bottom composer. You can still see the page between the controls. The skill checks this at both edges and verifies that the first and last items can scroll fully into view.

## Quick install

```bash
npx --yes github:gilzero/liquid-glass-modernization
```

This installs the skill for every supported agent found on your Mac. Start a new agent session, open your app's repository and ask:

> Modernize this app to Liquid Glass for iOS 27.

To upgrade, run the same command again. `bunx github:gilzero/liquid-glass-modernization` works the same way. If it says no supported agent was found, name yours, for example by adding `claude` to the end.

You can also have your coding agent do it. Paste this:

> Install this skill by running `npx --yes github:gilzero/liquid-glass-modernization`, then tell me which agents it was installed for.

## Requirements

- A Mac with a release version of Xcode 27 and a simulator runtime
- `python3`, which comes with Xcode's command line tools
- Node.js 18 or later, or Bun, for the installer

## Install options

Name agents to pick them, install into the current project instead of your user folder, or pin a [tagged version](https://github.com/gilzero/liquid-glass-modernization/tags):

```bash
npx --yes github:gilzero/liquid-glass-modernization claude codex
npx --yes github:gilzero/liquid-glass-modernization --project
npx --yes github:gilzero/liquid-glass-modernization#v1.0.1
```

| Option | Effect |
| --- | --- |
| `claude` `codex` `gemini` `antigravity` `all` | Agents to install for. Default: those found in your home folder |
| `--project [dir]` | Install into a project (default: current directory) |
| `--link` | Symlink to a local checkout instead of copying, for developing the skill |
| `--force` | Replace an existing symlink that points elsewhere |
| `--uninstall` | Remove the skill from the selected agents |
| `--dry-run` | Show what would change |

### Where it goes

| Agent | User install | Project install |
| --- | --- | --- |
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| OpenAI Codex | `~/.agents/skills/` | `.agents/skills/` |
| Gemini CLI | `~/.agents/skills/` | `.agents/skills/` |
| Google Antigravity | `~/.gemini/config/skills/` | `.agents/skills/` |

## Use

Open the app's repository and ask in your own words, for example "modernize this app to Liquid Glass for iOS 27" or "the bottom bar covers my list on iOS 27". To call the skill by name, use `/liquid-glass-modernization` in Claude Code or `$liquid-glass-modernization` in Codex.

The agent stops twice: after the screen audit, so you can approve the plan, and before anything is committed to main, pushed or released.

## Contents

| Path | Purpose |
| --- | --- |
| `SKILL.md` | The seven-step workflow |
| `references/sources.md` | Apple pages to read and known disagreements between them |
| `references/sdk-27-baseline.md` | Build, launch and behavior changes in the 27 SDKs |
| `references/api-catalog.md` | System replacements for hand-built UI, with availability |
| `references/visual-gold-standard.md` | Native screenshots and visual acceptance checks |
| `scripts/sdk_lookup.py` | Prints an API's declaration and availability from the installed SDK |
| `scripts/audit_scan.py` | Lists code that often blocks native Liquid Glass |
| `scripts/capture_variants.sh` | Screenshots a simulator screen in four appearance variants |
| `agents/openai.yaml` | Display details for Codex |
| `bin/install.js` | The installer |

## Keeping it current

Facts were checked against Xcode 27.3 (27C47) on 2026-12-19. After a new Xcode release, run `scripts/sdk_lookup.py` on the names in `references/api-catalog.md`, read the new release notes, and update the dates. Then bump `version` in `package.json` and tag the commit `v<version>`.

## License

[MIT](LICENSE)

update_20261219_110313_HKT_platypus_planet_🦫🪐
