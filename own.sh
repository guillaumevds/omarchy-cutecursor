#!/bin/bash
# Keeps the pet to files of its own, whatever it finds in their place. The rule is that it
# only makes new things, where there is nothing yet. What is there already is used if it
# is certain to be the pet's own, and otherwise stays as it is.
# build.sh and dye.sh source this, and main.c puts it in front of pointer.sh.
umask 022

left_alone() {  # <file or folder>
  echo "$1 was not made by this plugin, so it is left alone. Your pet can use that place once you move it away" >&2
  return 1
}

# own_file <file>: whether it is a plain file of yours, that others can't write to, and
# not a link to one.
own_file() { [[ ! -L $1 && -f $1 && -O $1 ]] && ((!(8#$(stat -c %a "$1") & 8#022))); }

# own_place <folder>: makes it if need be, and prints where it really is, links followed.
# Fails if anyone but you could put something else there: by writing in it, or in any of
# the folders above it. Where everyone may write but not touch what is another's, as in
# /tmp, is fine.
own_place() {
  local place above owner mode
  place=$(realpath -m "$1") || return
  above=$place
  while [[ ! -e $above ]]; do above=$(dirname "$above"); done  # what is to be made will be yours
  while :; do
    read -r owner mode < <(stat -c '%u %a' "$above") || return
    if ((owner != 0 && owner != UID || (8#$mode & 8#022) != 0 && (8#$mode & 8#1000) == 0)); then
      echo "Others can change what is in $above, so nothing below it is safe to use" >&2
      return 1
    fi
    [[ $above != / ]] || break
    above=$(dirname "$above")
  done
  mkdir -p "$place" || return
  printf %s "$place"
}

# own_cache: sets $cache to a folder that only you can get at. It carries a tag from the
# moment it is there, the usual one for a cache, so there is no doubt whose it is.
own_cache() {
  local place new tag="Signature: 8a477f597d28d172789f06886806bc55 (CuteCursor's)"
  place=$(own_place "${XDG_CACHE_HOME:-$HOME/.cache}") || return
  cache="$place/omarchy-cutecursor"
  if [[ -z $(ls -A "$cache" 2>/dev/null) ]]; then
    new=$(mktemp -d "$place/.omarchy-cutecursor.XXXXXX") || return
    # Only takes the place of nothing, or of an empty folder.
    { echo "$tag" >"$new/CACHEDIR.TAG" && mv -T "$new" "$cache" 2>/dev/null; } || rm -r "$new"
  fi
  if [[ -L $cache || ! -O $cache ]] || ! own_file "$cache/CACHEDIR.TAG" || [[ $(<"$cache/CACHEDIR.TAG") != "$tag" ]]; then
    left_alone "$cache"
    return
  fi
  chmod 700 "$cache"
}
