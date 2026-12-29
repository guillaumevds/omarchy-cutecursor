#!/bin/bash
# Swaps the pointer you have for the laser dot, and back:
#   pointer.sh laser <plugin folder> <pet>
#   pointer.sh restore <plugin folder> <pet>
# The pet goes by its process id. What you had is remembered, theme and size, so
# restore puts back exactly that. Unless the dot is no longer this pet's: a newer
# pet may have it by then, or you may have picked another pointer yourself.
set -euo pipefail

state="${XDG_STATE_HOME:-$HOME/.local/state}/cutecursor"
remembered="$state/previous-pointer"  # a line each: the theme, its size, and the pet that has the dot
pet=${3:-0}

# One at a time: a new pet may come as the last one is still leaving.
lock="${XDG_RUNTIME_DIR:?}/cutecursor.lock"
[[ ! -L $lock ]] || rm "$lock"
exec {turn}<>"$lock"
flock "$turn"

# Hyprland notes every change of the pointer in the desktop's settings, unless it was
# told not to. In that case all there is to go by is what it was started with.
noted() { [[ $(hyprctl getoption cursor:sync_gsettings_theme 2>/dev/null || true) == @("bool: true"|"int: 1")* ]]; }
setting() { gsettings get org.gnome.desktop.interface "$1" 2>/dev/null | tr -d "'" || true; }

recall() {  # sets theme, size and owner
  IFS= read -rn 200 theme && IFS= read -rn 9 size && IFS= read -rn 20 owner
} <"$remembered"

# Has Hyprland show a pointer: <theme> <size>. Keeps asking while it is stuck, for half
# a minute or so. Returns 6 if it still is, and something else if it is gone.
show() {
  local tries=0 answer
  while :; do
    hyprctl setcursor "$1" "$2" &>/dev/null && return
    answer=$?
    ((answer == 6 && ++tries < 6)) || return "$answer"
  done
}

fit() {  # makes sure of a size
  [[ $size =~ ^[1-9][0-9]*$ ]] || size=$(setting cursor-size)
  [[ $size =~ ^[1-9][0-9]*$ ]] || size=24
}

# Each drawing, and the other names it goes by.
declare -A names=([default]="left_ptr arrow" [pointer]="hand1 hand2")

in_place() {  # whether the laser dot is installed, and as it should be
  local shape name
  cmp -s "$drawn/index.theme" "$index" || return
  for shape in "${!names[@]}"; do
    own_file "$dot/cursors/$shape" && cmp -s "$drawn/$shape.xcursor" "$dot/cursors/$shape" || return
    for name in ${names[$shape]}; do [[ $dot/cursors/$name -ef $dot/cursors/$shape ]] || return; done
  done
}

theme="" size="" owner="" answer=0
case "${1:-}" in
laser)
  source "$2/own.sh"
  drawn="$2/cursors"
  dot="${XDG_DATA_HOME:-$HOME/.local/share}/icons/CuteCursor"
  own_folder "$dot"
  own_folder "$dot/cursors"
  index="$dot/index.theme"
  if [[ -e $index || -L $index ]] && ! { own_file "$index" && grep -q "CuteCursor's pets" "$index"; }; then
    echo "$dot is another theme of that name, so it is left alone" >&2
    exit 1
  fi
  if ! in_place; then
    find "$dot" -name 'new.*' -type f -delete  # left by a run that was cut short
    put "$index" <"$drawn/index.theme"
    for shape in "${!names[@]}"; do
      put "$dot/cursors/$shape" <"$drawn/$shape.xcursor"
      for name in ${names[$shape]}; do ln -sfT "$shape" "$dot/cursors/$name"; done
    done
  fi

  own_folder "$state"
  noted || { theme=${HYPRCURSOR_THEME:-${XCURSOR_THEME:-}} size=${HYPRCURSOR_SIZE:-${XCURSOR_SIZE:-}}; }
  theme=${theme:-$(setting cursor-theme)} size=${size:-$(setting cursor-size)}
  if [[ $theme == CuteCursor ]]; then  # still there, from this pet or the last
    theme=""
    ! own_file "$remembered" || recall || true
  fi
  fit
  printf '%s\n' "${theme:-default}" "$size" "$pet" | put "$remembered"
  show CuteCursor "$size"
  ;;
restore)
  # Without own.sh: the plugin may be gone by now.
  [[ ! -L $state && ! -L $remembered && -f $remembered && -O $remembered ]] || exit 0  # nothing to undo
  recall || true
  [[ $owner =~ ^[0-9]+$ ]] || owner=0
  if [[ $owner != "$pet" ]] && grep -sqx cutecursor "/proc/$owner/comm"; then exit 0; fi
  fit
  if ! noted || [[ $(setting cursor-theme) == CuteCursor ]]; then
    show "${theme:-default}" "$size" || answer=$?
    if ((answer)); then
      if ((answer != 6)) && [[ $(setting cursor-theme) == CuteCursor ]]; then  # you logged out, and the settings are kept
        gsettings set org.gnome.desktop.interface cursor-theme "${theme:-default}"
        gsettings set org.gnome.desktop.interface cursor-size "$size"
      fi
      exit 0  # still remembered, for the next pet to undo
    fi
  fi
  rm -f "$remembered"
  rmdir --ignore-fail-on-non-empty "$state"
  ;;
*)
  echo "Usage: pointer.sh laser|restore <plugin folder> <pet>" >&2
  exit 1
  ;;
esac
