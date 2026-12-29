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
lock="${XDG_RUNTIME_DIR:?}/cutecursor.lock"
[[ ! -L $lock ]] || rm "$lock"
exec {turn}<>"$lock"
flock "$turn"

# Each drawing, and the other names it goes by.
declare -A names=([default]="left_ptr arrow" [pointer]="hand1 hand2")

in_place() {  # whether the laser dot is installed, and as it should be
  local shape name
  cmp -s "$drawn/index.theme" "$index" || return
  for shape in "${!names[@]}"; do
    own_file "$theme/cursors/$shape" && cmp -s "$drawn/$shape.xcursor" "$theme/cursors/$shape" || return
    for name in ${names[$shape]}; do [[ $theme/cursors/$name -ef $theme/cursors/$shape ]] || return; done
  done
}

case "${1:-}" in
laser)
  source "$2/own.sh"
  drawn="$2/cursors"
  theme="${XDG_DATA_HOME:-$HOME/.local/share}/icons/CuteCursor"
  own_folder "$theme"
  own_folder "$theme/cursors"
  index="$theme/index.theme"
  if [[ -e $index || -L $index ]] && ! { own_file "$index" && grep -q "CuteCursor's pets" "$index"; }; then
    echo "$theme is another theme of that name, so it is left alone" >&2
    exit 1
  fi
  if ! in_place; then
    find "$theme" -name 'new.*' -type f -delete  # left by a run that was cut short
    put "$index" <"$drawn/index.theme"
    for shape in "${!names[@]}"; do
      put "$theme/cursors/$shape" <"$drawn/$shape.xcursor"
      for name in ${names[$shape]}; do ln -sfT "$shape" "$theme/cursors/$name"; done
    done
  fi

  current=$(gsettings get org.gnome.desktop.interface cursor-theme 2>/dev/null | tr -d "'") || current=""
  own_folder "$state"
  if [[ $current != CuteCursor ]] || ! own_file "$remembered"; then
    [[ $current == CuteCursor ]] && current=""
    printf '%s\n' "${HYPRCURSOR_THEME:-${XCURSOR_THEME:-${current:-default}}}" | put "$remembered"
  fi
  hyprctl setcursor CuteCursor "$size" >/dev/null
  ;;
restore)
  # Without own.sh: the plugin may be gone by now.
  [[ ! -L $state && ! -L $remembered && -f $remembered && -O $remembered ]] || exit 0  # it isn't ours to undo
  IFS= read -r previous <"$remembered" || true
  hyprctl setcursor "${previous:-default}" "$size" >/dev/null
  rm -f "$remembered"
  rmdir --ignore-fail-on-non-empty "$state"
  ;;
*)
  echo "Usage: pointer.sh laser <plugin folder> | restore" >&2
  exit 1
  ;;
esac
