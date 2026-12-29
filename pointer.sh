#!/bin/bash
# Swaps the pointer you have for the laser dot, and back:
#   pointer.sh laser <plugin folder> <pet>
#   pointer.sh restore <plugin folder> <pet>
# The pet goes by its process id. What you had is remembered, theme and size, so
# restore puts back exactly that. Unless the dot is no longer this pet's: a newer
# pet may have it by then, or you may have picked another pointer yourself.
# Needs own.sh before it. The pet has both in memory, as the plugin may be gone by the end.
set -euo pipefail

pet=${3:-0}

# What is only for as long as you are logged in goes in the place for that. Each Hyprland
# has a pointer of its own, should there be more than one.
place=$(own_place "${XDG_RUNTIME_DIR:?}")
session="$place/cutecursor-${HYPRLAND_INSTANCE_SIGNATURE:?}"
remembered="$session.pointer"  # a line each: the title, the theme, its size, and the pet that has the dot
title="CuteCursor gives this pointer back:"
lock="$session.lock"

patience=8  # seconds, for any program that is asked something

# One at a time: a new pet may come as the last one is still leaving.
if [[ -e $lock || -L $lock ]] && ! own_file "$lock"; then left_alone "$lock"; fi
exec {turn}<>"$lock"
if ! flock -w $((8 * patience)) "$turn"; then
  echo "another pet is still busy with the pointer" >&2
  exit 1
fi

# Hyprland notes every change of the pointer in the desktop's settings, unless it was
# told not to. In that case all there is to go by is what it was started with.
noted() {  # 1 if it doesn't, 2 if it won't say
  local answer=""
  IFS= read -rn 40 answer < <(timeout "$patience" hyprctl getoption cursor:sync_gsettings_theme 2>/dev/null) || true
  case $answer in
  "bool: true" | "int: 1") return 0 ;;
  "bool: false" | "int: 0") return 1 ;;
  *) return 2 ;;
  esac
}

setting() {  # <key>: what the desktop's settings say, without the quotes. Fails if they say nothing
  local value=""
  IFS= read -rn 250 value < <(timeout "$patience" gsettings get org.gnome.desktop.interface "$1" 2>/dev/null) || return
  [[ $value != [\'\"]*[\'\"] ]] || value=${value:1:-1}
  printf %s "$value"
}

is_theme() { [[ -n $1 && ${#1} -lt 200 && $1 != *[[:cntrl:]]* ]]; }
is_size() { [[ $1 =~ ^[1-9][0-9]{0,3}$ ]]; }

record() { printf '%s\n' "$title" "$theme" "$size" "$1"; }

theme="" size="" owner=""
recall() {  # sets those three. Fails if there is nothing to recall, or if it isn't ours and whole
  own_file "$remembered" || return
  { read -r && IFS= read -r theme && read -r size && read -r owner; } < <(head -c 400 "$remembered" | tr -d '\0') || true
  if is_theme "$theme" && is_size "$size" && [[ $owner =~ ^[0-9]+$ ]] && record "$owner" | cmp -s - "$remembered"; then return; fi
  theme="" size="" owner=""
  return 1
}

remember() {
  local new
  new=$(mktemp "$remembered.XXXXXX")
  if record "$pet" >"$new" && mv -fT "$new" "$remembered"; then return; fi
  rm -f "$new"
  return 1
}

# Has Hyprland show a pointer: <theme> <size>. Keeps asking while it is stuck, for half
# a minute or so. Returns 6 if it still is, and something else if it is gone.
show() {
  local tries=0 answer
  while :; do
    timeout "$patience" hyprctl setcursor "$1" "$2" &>/dev/null && return
    answer=$?
    ((answer != 124)) || answer=6  # out of patience
    ((answer == 6 && ++tries < 6)) || return "$answer"
  done
}

fit() {  # makes sure of a theme and a size
  is_theme "$theme" || theme=default
  is_size "$size" || size=$(setting cursor-size) || true
  is_size "$size" || size=24
}

# Each drawing, and the other names it goes by. Should they ever change, the theme needs
# a new name, for one that is there already is never changed.
declare -A names=([default]="left_ptr arrow" [pointer]="hand1 hand2")

install_dot() {
  local new shape name
  new=$(mktemp -d "$(dirname "$dot")/.CuteCursor.XXXXXX")
  # shellcheck disable=SC2064  # as it is now
  trap "rm -rf ${new@Q}" EXIT
  mkdir "$new/cursors"
  cat "$drawn/index.theme" >"$new/index.theme"
  for shape in "${!names[@]}"; do
    cat "$drawn/$shape.xcursor" >"$new/cursors/$shape"
    for name in ${names[$shape]}; do ln -s "$shape" "$new/cursors/$name"; done
  done
  chmod 755 "$new"
  mv -T "$new" "$dot" 2>/dev/null || true  # only takes the place of nothing, or of an empty folder
}

is_dot() {  # whether what is there is the laser dot, to the last bit
  local shape name
  same() { own_file "$1" && cmp -s "$1" "$2"; }
  [[ ! -L $dot && -O $dot && ! -L $dot/cursors && -O $dot/cursors ]] || return
  own_place "$dot/cursors" >/dev/null || return
  same "$dot/index.theme" "$drawn/index.theme" || return
  for shape in "${!names[@]}"; do
    same "$dot/cursors/$shape" "$drawn/$shape.xcursor" || return
    for name in ${names[$shape]}; do
      [[ $dot/cursors/$name -ef $dot/cursors/$shape ]] || same "$dot/cursors/$name" "$drawn/$shape.xcursor" || return
    done
  done
}

case "${1:-}" in
laser)
  if ! recall && [[ -e $remembered || -L $remembered ]]; then left_alone "$remembered"; fi
  drawn="$2/cursors"
  dot=$(own_place "${XDG_DATA_HOME:-$HOME/.local/share}/icons")/CuteCursor
  ! nothing_in "$dot" || install_dot
  is_dot || left_alone "$dot"

  now="" now_size="" answer=0
  noted || answer=$?
  ((answer != 1)) || { now=${HYPRCURSOR_THEME:-${XCURSOR_THEME:-}} now_size=${HYPRCURSOR_SIZE:-${XCURSOR_SIZE:-}}; }
  if [[ -z $now ]] && ! now=$(setting cursor-theme) && [[ -z $theme ]]; then
    echo "there is no telling which pointer you have, so you keep it" >&2
    exit 1
  fi
  [[ -n $now_size ]] || now_size=$(setting cursor-size) || true
  # If that is the dot, from this pet or the last, what was remembered still goes.
  [[ -z $now || $now == CuteCursor ]] || theme=$now size=$now_size
  fit
  remember
  show CuteCursor "$size"
  ;;
restore)
  recall || exit 0  # nothing to undo
  if [[ $owner != "$pet" ]] && grep -sqx cutecursor "/proc/$owner/comm"; then exit 0; fi
  now=$(setting cursor-theme) || now=CuteCursor  # as far as we know
  if ! noted || [[ $now == CuteCursor ]]; then
    answer=0
    show "$theme" "$size" || answer=$?
    if ((answer)); then
      if ((answer != 6)) && [[ $now == CuteCursor ]]; then  # you logged out, and the settings are kept
        timeout "$patience" gsettings set org.gnome.desktop.interface cursor-theme "$theme"
        timeout "$patience" gsettings set org.gnome.desktop.interface cursor-size "$size"
      fi
      exit 0  # still remembered, for the next pet to undo
    fi
  fi
  rm "$remembered"
  ;;
*)
  echo "Usage: pointer.sh laser|restore <plugin folder> <pet>" >&2
  exit 1
  ;;
esac
