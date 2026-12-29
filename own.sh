#!/bin/bash
# Keeps the pet to files of its own, whatever it finds in their place.
# For the other scripts to source: build.sh, dye.sh and pointer.sh.

# own_folder <folder>: makes it if need be. A link, or a folder of someone else's, won't do.
own_folder() {
  [[ -L $1 ]] || mkdir -p "$1"
  [[ ! -L $1 && -d $1 && -O $1 ]] && return
  echo "$1 is a link or not yours, so it is left alone" >&2
  return 1
}

# own_file <file>: whether it is a plain file of yours, and not a link to one.
own_file() { [[ ! -L $1 && -f $1 && -O $1 ]]; }

# put <file>: fills it with what comes in. Always a new file that takes the place of
# what was there, so nothing is ever written through a link.
put() {
  local new
  new=$(mktemp "$(dirname "$1")/new.XXXXXX")
  cat >"$new"
  chmod 644 "$new"
  mv -fT "$new" "$1"
}
