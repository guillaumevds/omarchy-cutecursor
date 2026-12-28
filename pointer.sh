#!/bin/bash
# Swaps the arrow for the laser dot, and back:
#   pointer.sh laser <plugin folder>
#   pointer.sh restore
# The theme you had is remembered, so restore puts back exactly that one.
set -euo pipefail

state="${XDG_STATE_HOME:-$HOME/.local/state}/cutecursor"
remembered="$state/previous-pointer"
size=${HYPRCURSOR_SIZE:-${XCURSOR_SIZE:-24}}

# One at a time: a new pet may come as the last one is still leaving.
exec {turn}>"${XDG_RUNTIME_DIR:?}/cutecursor.lock"
flock "$turn"

case "${1:-}" in
laser)
  drawn="$2/cursors"
  theme="${XDG_DATA_HOME:-$HOME/.local/share}/icons/CuteCursor"
  if ! { cmp -s "$drawn/index.theme" "$theme/index.theme" &&
    cmp -s "$drawn/default.xcursor" "$theme/cursors/default" &&
    cmp -s "$drawn/pointer.xcursor" "$theme/cursors/pointer"; }; then
    mkdir -p "$theme/cursors"
    # The arrow and the hand go by several names.
    for name in left_ptr arrow; do ln -sf default "$theme/cursors/$name"; done
    for name in hand1 hand2; do ln -sf pointer "$theme/cursors/$name"; done
    cp "$drawn/index.theme" "$theme/index.theme"
    cp "$drawn/default.xcursor" "$theme/cursors/default"
    cp "$drawn/pointer.xcursor" "$theme/cursors/pointer"
  fi

  current=$(gsettings get org.gnome.desktop.interface cursor-theme 2>/dev/null | tr -d "'") || current=""
  if [[ $current != CuteCursor || ! -f $remembered ]]; then
    [[ $current == CuteCursor ]] && current=""
    mkdir -p "$state"
    printf '%s\n' "${HYPRCURSOR_THEME:-${XCURSOR_THEME:-${current:-default}}}" >"$remembered"
  fi
  hyprctl setcursor CuteCursor "$size" >/dev/null
  ;;
restore)
  [[ -f $remembered ]] || exit 0  # it isn't ours to undo
  previous=$(<"$remembered")
  hyprctl setcursor "${previous:-default}" "$size" >/dev/null
  rm -f "$remembered"
  rmdir --ignore-fail-on-non-empty "$state"
  ;;
*)
  echo "Usage: pointer.sh laser <plugin folder> | restore" >&2
  exit 1
  ;;
esac
