#!/usr/bin/env python3
# @file: sdk_lookup.py
# @desc: find Apple SDK declarations and availability
"""Look up API names in the installed Apple SDK and print each declaration with its availability.

Usage: sdk_lookup.py [--sdk iphoneos|macosx|...] NAME [NAME ...]
Exit status: 0 if every name was found, 1 if any is missing, 2 on a usage or toolchain error.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

FRAMEWORKS = ("SwiftUI", "SwiftUICore", "UIKit", "UIKitCore", "AppKit")
SWIFT_DECLARATION = r"\b(?:func|var|let|case|struct|class|enum|protocol|actor|typealias|macro|associatedtype)\s+"
AVAILABILITY = re.compile(r"@available\([^)]*\)")
OBJC_AVAILABILITY = re.compile(r"API_(?:AVAILABLE|UNAVAILABLE|DEPRECATED\w*)\((?:[^()]|\([^()]*\))*\)")
MAX_RESULTS = 12


def sdk_path(sdk):
    result = subprocess.run(["xcrun", "--sdk", sdk, "--show-sdk-path"], check=False, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"xcrun could not find SDK '{sdk}': {result.stderr.strip()}", file=sys.stderr)
        raise SystemExit(2)
    return Path(result.stdout.strip())


def swift_interfaces(frameworks_dir):
    for name in FRAMEWORKS:
        module = frameworks_dir / f"{name}.framework" / "Modules" / f"{name}.swiftmodule"
        # One architecture is enough; the public API is the same in each.
        for interface in sorted(module.glob("arm64*.swiftinterface"))[:1]:
            yield name, interface


def shorten(text, limit=240):
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"@_[\w.:]+(?:\([^)]*\))?\s*|@preconcurrency\s*|@inlinable\s*|@export\(\w+\)\s*|, ~Swift(?:\.|::)Sendable", "", text)
    text = re.sub(r"\b(?:SwiftUICore|SwiftUI|Swift|_Concurrency)(?:\.|::)", "", text)
    return text if len(text) <= limit else text[: limit - 1] + "…"


def search_swift(interface, patterns, found):
    """Walk the interface, carrying the availability of enclosing declarations down to members."""
    scopes = []
    pending = []
    for line in interface.read_text(errors="replace").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith(("//", "#")):
            continue
        attributes = AVAILABILITY.findall(stripped)
        pending.extend(attributes)
        remainder = AVAILABILITY.sub("", stripped).strip()
        if not remainder:
            continue
        # Other attributes can sit on their own line between @available and the declaration.
        if remainder.startswith("@") and not re.search(SWIFT_DECLARATION + r"|\b(?:extension|init|subscript)\b", remainder):
            continue
        for name, pattern in patterns.items():
            if pattern.search(remainder):
                own = list(pending)
                inherited = [item for scope in scopes for item in scope["availability"]]
                owner = next((scope["name"] for scope in reversed(scopes) if scope["name"]), "")
                found[name].append((interface.parent.stem, owner, shorten(remainder), own, inherited))
        opens, closes = remainder.count("{"), remainder.count("}")
        for index in range(max(0, opens - closes)):
            header = re.search(r"\b(?:extension|struct|class|enum|protocol|actor)\s+([\w.:]+)", remainder)
            scopes.append({
                "availability": pending if index == 0 else [],
                "name": shorten(header.group(1)) if header and index == 0 else "",
            })
        for _ in range(max(0, closes - opens)):
            if scopes:
                scopes.pop()
        pending = []


def header_availability(lines, index):
    """Objective-C availability can sit on the declaration, above an @interface, or after an enum's closing brace."""
    stripped = lines[index].strip()
    own = OBJC_AVAILABILITY.findall(stripped)
    if stripped.startswith("@interface"):
        for line in reversed(lines[max(0, index - 5):index]):
            if line.strip().startswith(("@", "}", "///", "*/")):
                break
            own = OBJC_AVAILABILITY.findall(line) + own
    elif stripped.startswith("typedef NS_"):
        closing = next((line for line in lines[index:] if line.strip().startswith("}")), "")
        own += OBJC_AVAILABILITY.findall(closing)
    return own


def search_headers(frameworks_dir, names, found):
    starts = ("@interface", "@property", "@protocol", "- (", "+ (", "typedef", "UIKIT_EXTERN", "APPKIT_EXTERN")
    for framework in ("UIKit", "AppKit"):
        for header in sorted((frameworks_dir / f"{framework}.framework" / "Headers").glob("*.h")):
            text = header.read_text(errors="replace")
            wanted = [name for name in names if name in text]
            if not wanted:
                continue
            lines = text.splitlines()
            owner = ""
            for index, line in enumerate(lines):
                stripped = line.strip()
                header_type = re.match(r"@(?:interface|protocol)\s+(\w+)(?!.*;)", stripped)
                if header_type:
                    owner = header_type.group(1)
                for name in wanted:
                    exact = re.escape(name)
                    is_enum_case = re.match(rf"{exact}\b.*(?:API_|=|,)", stripped)
                    if not is_enum_case and not (stripped.startswith(starts) and re.search(rf"\b{exact}\b", stripped)):
                        continue
                    # A category reopens a class; it is not the declaration being looked up.
                    if re.match(r"@interface\s+\w+\s*\(", stripped):
                        continue
                    location = f"{framework}/{header.name}:{index + 1}"
                    found[name].append((location, owner, shorten(stripped), header_availability(lines, index), []))
                if stripped == "@end":
                    owner = ""


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--sdk", default="iphoneos", help="SDK to search (default: iphoneos)")
    parser.add_argument("names", nargs="+", metavar="NAME", help="exact symbol name, without its argument labels")
    arguments = parser.parse_args()

    root = sdk_path(arguments.sdk)
    frameworks_dir = root / "System" / "Library" / "Frameworks"
    print(f"SDK: {root.name}")
    patterns = {name: re.compile(SWIFT_DECLARATION + re.escape(name) + r"(?![\w])") for name in arguments.names}
    found = {name: [] for name in arguments.names}
    for _, interface in swift_interfaces(frameworks_dir):
        search_swift(interface, patterns, found)
    search_headers(frameworks_dir, arguments.names, found)

    missing = False
    for name, results in found.items():
        print(f"\n== {name}")
        if not results:
            missing = True
            print("   NOT IN THIS SDK: do not guess a signature; report it and look for the shipping name")
            continue
        unique = list(dict.fromkeys((m, o, d, tuple(own), tuple(inherited)) for m, o, d, own, inherited in results))
        for module, owner, declaration, own, inherited in unique[:MAX_RESULTS]:
            print(f"   {declaration}")
            print(f"     in: {module}{' / ' + owner if owner else ''}")
            print(f"     available: {' '.join(own) or 'not stated on the declaration'}")
            if inherited:
                print(f"     enclosing: {' '.join(dict.fromkeys(inherited))}")
        if len(unique) > MAX_RESULTS:
            print(f"   … {len(unique) - MAX_RESULTS} more")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
