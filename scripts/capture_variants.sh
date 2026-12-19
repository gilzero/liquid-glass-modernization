#!/bin/bash
# @file: capture_variants.sh
# @desc: screenshot simulator appearance variants
#
# Usage: capture_variants.sh SIMULATOR_UDID OUTPUT_DIR NAME
# NAME is <screen>-<device>-<state>-<before|after>, for example notes-iphone-scrolled-after.
# Put the app in the state to capture first. The simulator's original settings are restored.
set -euo pipefail

if [ "$#" -ne 3 ]; then
  sed -n '5,7p' "$0" | sed 's/^# //' >&2
  exit 2
fi

simulator=$1
output_directory=$2
name=$3
largest_text=accessibility-extra-extra-extra-large
# The app needs a moment to redraw after a trait change; raise this for slow screens.
settle_seconds=${SETTLE_SECONDS:-2}

if [ "$simulator" = booted ]; then
  echo "Pass a UDID: 'booted' is ambiguous when several simulators are running." >&2
  exit 2
fi

original_appearance=$(xcrun simctl ui "$simulator" appearance)
original_text=$(xcrun simctl ui "$simulator" content_size)
original_contrast=$(xcrun simctl ui "$simulator" increase_contrast)

restore_settings() {
  xcrun simctl ui "$simulator" appearance "$original_appearance"
  xcrun simctl ui "$simulator" content_size "$original_text"
  xcrun simctl ui "$simulator" increase_contrast "$original_contrast"
}
trap restore_settings EXIT

capture() {
  sleep "$settle_seconds"
  xcrun simctl io "$simulator" screenshot "$output_directory/$name-$1.png" >/dev/null 2>&1
  echo "$output_directory/$name-$1.png"
}

mkdir -p "$output_directory"
xcrun simctl ui "$simulator" appearance light
xcrun simctl ui "$simulator" content_size large
xcrun simctl ui "$simulator" increase_contrast disabled
capture light

xcrun simctl ui "$simulator" appearance dark
capture dark

xcrun simctl ui "$simulator" appearance light
xcrun simctl ui "$simulator" increase_contrast enabled
capture contrast

xcrun simctl ui "$simulator" increase_contrast disabled
xcrun simctl ui "$simulator" content_size "$largest_text"
capture largest-text
