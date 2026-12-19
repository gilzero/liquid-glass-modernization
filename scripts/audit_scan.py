#!/usr/bin/env python3
# @file: audit_scan.py
# @desc: list Liquid Glass audit leads
"""Scan an Apple project read-only for code that often blocks native Liquid Glass.

Usage: audit_scan.py [PROJECT_DIR] [--max-per-group N]
Each hit is a lead to read in context, not a defect. Dynamic code and screens built by
dependencies will not show up, so the screen-by-screen audit is still needed.
"""
import argparse
import os
import re
import sys
from pathlib import Path

SKIPPED_DIRECTORIES = {
    ".git", ".build", "build", "DerivedData", "Pods", "Carthage", "node_modules", "SourcePackages",
    "checkouts", "vendor", ".swiftpm", "xcuserdata",
}
SKIPPED_SUFFIXES = (".xcarchive", ".framework", ".xcframework", ".app", ".xcresult")
SOURCE = (".swift", ".m", ".mm", ".h")
CONFIGURATION = (".plist", ".pbxproj", ".xcconfig", ".yml", ".yaml", ".entitlements")

GROUPS = [
    ("Baseline: compatibility key to remove", CONFIGURATION, r"UIDesignRequiresCompatibility"),
    ("Baseline: deployment targets", CONFIGURATION, r"(?:IPHONEOS|MACOSX)_DEPLOYMENT_TARGET|deploymentTarget"),
    ("Baseline: scene manifest and launch screen", CONFIGURATION, r"UIApplicationSceneManifest|UILaunchScreen|UILaunchStoryboard"),
    ("Baseline: full screen and orientation limits", CONFIGURATION, r"UIRequiresFullScreen|UISupportedInterfaceOrientations"),
    ("Baseline: app-delegate life cycle", SOURCE, r"applicationDidBecomeActive|applicationWillResignActive|applicationDidEnterBackground|applicationWillEnterForeground|configurationForConnecting|UIApplicationDelegateAdaptor"),
    ("Baseline: global window, screen or orientation", SOURCE, r"\.keyWindow\b|UIApplication\.shared\.windows|UIScreen\.main|\[UIScreen mainScreen\]|\.interfaceOrientation\b|userInterfaceIdiom"),
    ("Baseline: @State assigned from init", SOURCE, r"\b_\w+\s*=\s*State\s*\("),
    ("Baseline: @State holding a new object", SOURCE, r"@State\s+(?:private\s+)?var\s+\w+(?:\s*:\s*\w+)?\s*=\s*[A-Z]\w*(?:Model|Store|Manager|Controller|Service|Coordinator|Client)\("),
    ("Baseline: builder types named in TN3211", SOURCE, r"\bTupleView\b|@resultBuilder"),
    ("Baseline: tab selection delegate", SOURCE, r"tabBarController\(.*shouldSelect|shouldSelectViewController"),
    ("Bars: hidden or restyled system bars", SOURCE, r"toolbarBackground|toolbarVisibility|navigationBarHidden|UINavigationBarAppearance|UITabBarAppearance|UIToolbarAppearance|\.appearance\(\)|barTintColor|setBackgroundImage"),
    ("Bars: safeAreaInset (safeAreaBar drives the edge effect)", SOURCE, r"\.safeAreaInset\("),
    ("Bars: explicit scroll edge effect", SOURCE, r"scrollEdgeEffectStyle|scrollEdgeEffectHidden|EdgeEffect\.style|EdgeEffect\.isHidden"),
    ("Bars: minimization", SOURCE, r"tabBarMinimizeBehavior|toolbarMinimi[sz]\w+|hidesBarsOnSwipe|barMinimizeBehavior"),
    ("Look-alikes: materials, blurs and gradients", SOURCE, r"UIVisualEffectView|UIBlurEffect|NSVisualEffectView|\.(?:ultraThin|thin|regular|thick|ultraThick|bar)Material\b|LinearGradient\(|CAGradientLayer|\.blur\(radius|\.background\(\.bar\)"),
    ("Glass used by hand", SOURCE, r"\.glassEffect\(|GlassEffectContainer|UIGlassEffect|NSGlassEffectView|\.buttonStyle\(\.glass"),
    ("Layout: content kept away from bars", SOURCE, r"ignoresSafeArea|edgesIgnoringSafeArea|contentInsetAdjustmentBehavior|automaticallyAdjustsScrollViewInsets|additionalSafeAreaInsets|\.contentInset\b|contentMargins"),
    ("Layout: literal bar heights", SOURCE, r"\.(?:padding\(\.(?:top|bottom),|frame\(height:)\s*(?:44|49|64|83|88|34)\b"),
    ("UIKit content inside SwiftUI", SOURCE, r"UIViewRepresentable|UIViewControllerRepresentable|NSViewRepresentable|WKWebView|UITextView\b|UIScrollView\b"),
    ("Search", SOURCE, r"\.searchable\(|UISearchController|UISearchBar|role:\s*\.search|UISearchTab"),
    ("Replaceable: overflow menus", SOURCE, r"[\"']ellipsis(?:\.circle)?[\"']"),
    ("Replaceable: segmented view switchers", SOURCE, r"pickerStyle\(\.segmented\)|UISegmentedControl|SegmentedPickerStyle"),
    ("Replaceable: unsaved-changes guards", SOURCE, r"interactiveDismissDisabled|isModalInPresentation"),
]


def project_files(root):
    for directory, subdirectories, files in os.walk(root):
        subdirectories[:] = sorted(
            name for name in subdirectories
            if name not in SKIPPED_DIRECTORIES and not name.endswith(SKIPPED_SUFFIXES)
        )
        for name in sorted(files):
            if name.endswith(SOURCE + CONFIGURATION):
                yield Path(directory) / name


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("project", nargs="?", default=".", type=Path)
    parser.add_argument("--max-per-group", type=int, default=25, help="hits to print per group (default: 25)")
    arguments = parser.parse_args()
    root = arguments.project.resolve()
    if not root.is_dir():
        parser.error(f"not a directory: {root}")

    compiled = [(title, suffixes, re.compile(pattern)) for title, suffixes, pattern in GROUPS]
    hits = {title: [] for title, _, _ in GROUPS}
    unreadable = []
    file_count = 0
    for path in project_files(root):
        file_count += 1
        try:
            lines = path.read_text(errors="replace").splitlines()
        except OSError as error:
            unreadable.append(f"{path.relative_to(root)}: {error.strerror}")
            continue
        for number, line in enumerate(lines, start=1):
            stripped = line.strip()
            if stripped.startswith(("//", "#import")):
                continue
            for title, suffixes, pattern in compiled:
                if path.name.endswith(suffixes) and pattern.search(line):
                    hits[title].append(f"{path.relative_to(root)}:{number}: {stripped[:160]}")

    if file_count == 0:
        print(f"No Swift, Objective-C or Xcode configuration files under {root}. Check the path.", file=sys.stderr)
        return 1
    print(f"Scanned {file_count} files under {root}")
    for title, results in hits.items():
        if not results:
            continue
        print(f"\n## {title} ({len(results)})")
        for result in results[: arguments.max_per_group]:
            print(f"- {result}")
        if len(results) > arguments.max_per_group:
            print(f"- … {len(results) - arguments.max_per_group} more (raise --max-per-group to see them)")
    if unreadable:
        print("\n## Unreadable files\n" + "\n".join(f"- {item}" for item in unreadable))
    print("\n## No hits\n" + "\n".join(f"- {title}" for title, results in hits.items() if not results))
    return 0


if __name__ == "__main__":
    sys.exit(main())
