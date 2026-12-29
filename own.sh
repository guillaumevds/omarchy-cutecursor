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
# the folders above it. That goes for /tmp as well.
own_place() {
  local place above owner mode
  place=$(realpath -m "$1") || return
  above=$place
  while [[ ! -e $above ]]; do above=$(dirname "$above"); done  # what is to be made will be yours
  while :; do
    read -r owner mode < <(stat -c '%u %a' "$above") || return
    if ((owner != 0 && owner != UID || (8#$mode & 8#022) != 0)); then
      echo "Others can change what is in $above, so nothing below it is safe to use" >&2
      return 1
    fi
    [[ $above != / ]] || break
    above=$(dirname "$above")
  done
  mkdir -p "$place" || return
  printf %s "$place"
}

# nothing_in <folder>: whether there is nothing in it, or no such folder.
nothing_in() { [[ -z $(find "$1" -mindepth 1 -maxdepth 1 -printf x -quit 2>/dev/null) ]]; }

# own_cache: sets $cache to a folder that only you can get at. It carries a tag from the
# moment it is there, the usual one for a cache, so there is no doubt whose it is.
own_cache() {
  local place new tag="Signature: 8a477f597d28d172789f06886806bc55 (CuteCursor's)"
  place=$(own_place "${XDG_CACHE_HOME:-$HOME/.cache}") || return
  cache="$place/omarchy-cutecursor"
  if nothing_in "$cache"; then
    new=$(mktemp -d "$place/.omarchy-cutecursor.XXXXXX") || return
    # Only takes the place of nothing, or of an empty folder.
    { echo "$tag" >"$new/CACHEDIR.TAG" && mv -T "$new" "$cache" 2>/dev/null; } || rm -r "$new"
  fi
  if [[ -L $cache || ! -O $cache ]] || ! own_file "$cache/CACHEDIR.TAG" || ! cmp -s "$cache/CACHEDIR.TAG" - <<<"$tag"; then
    left_alone "$cache"
    return
  fi
  chmod 700 "$cache"
}

# What is kept in the cache has its checksum next to it, as <file>.sum. That tells whether
# it is still, to the last bit, what was put there.

checksum() {  # of what comes in; fails rather than give half an answer
  local sum
  sum=$(sha256sum) && [[ $sum =~ ^[0-9a-f]{64} ]] && echo "${BASH_REMATCH[0]}"
}

# sealed <file>: whether it is what was kept there. If so it stays open, as $opened, for
# who wants to be sure to use the very file that was checked.
sealed() {
  local sum
  own_file "$1" && own_file "$1.sum" || return
  exec {opened}<"$1"
  if [[ -f /proc/self/fd/$opened && -O /proc/self/fd/$opened ]] && sum=$(checksum <&"$opened") && cmp -s "$1.sum" - <<<"$sum"; then return; fi
  exec {opened}<&-
  return 1
}

# keep <new> <file>: moves a new file there, checksum first.
keep() {
  checksum <"$1" >"$1.sum" && mv -fT "$1.sum" "$2.sum" && mv -fT "$1" "$2"
}

# tidy <file> <kind>: deletes what else was kept of a kind. A name proves nothing, so what
# is not exactly as it was kept stays.
tidy() {
  local sum old
  for sum in "$cache/$2"-*.sum; do
    old=${sum%.sum}
    if [[ $old != "$1" ]] && sealed "$old"; then
      exec {opened}<&-
      rm "$old" "$sum"
    fi
  done
}
