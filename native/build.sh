#!/bin/bash
# Builds the pet, and starts it:
#   build.sh                         once per version of its source; quick if it is there
#   build.sh start <plugin folder>   becomes the pet that was built
# Everything it needs comes with Omarchy: base-devel and wayland.
set -euo pipefail

here=$(dirname "$(readlink -f "$0")")
# shellcheck source=own.sh
source "$here/../own.sh"
own_cache
version=$(cat "$here"/build.sh "$here"/*.[ch] "$here"/protocol/*.xml | sha256sum | cut -c1-16)
binary="$cache/cutecursor-$version"

# Opens the pet, as $opened, and sees whether that is the very file that was built. From
# then on it goes by what is open and not by its name, which could come to mean another.
open_pet() {
  local file
  own_file "$binary" && own_file "$binary.sum" || return
  exec {file}<"$binary"
  opened="/proc/self/fd/$file"
  [[ -f $opened && -O $opened && $(sha256sum <&"$file") == "$(<"$binary.sum")" ]]
}

if [[ ${1:-} == start ]]; then
  if ! open_pet; then
    echo "it is not the pet that was built" >&2
    exit 1
  fi
  exec -a cutecursor "$opened" "${@:2}"
fi

if ! open_pet; then
  work=$(mktemp -d "$cache/building.XXXXXX")
  trap 'rm -rf "${work:?}"' EXIT

  for protocol in "$here"/protocol/*.xml; do
    name=$(basename "$protocol" .xml)
    wayland-scanner client-header "$protocol" "$work/$name.h"
    wayland-scanner private-code "$protocol" "$work/$name.c"
  done
  cc -std=c17 -D_GNU_SOURCE -O2 -Wall -Wextra \
    -D_FORTIFY_SOURCE=3 -fstack-protector-strong -fPIE -pie -Wl,-z,relro,-z,now -s \
    -isystem "$work" -o "$work/cutecursor" "$here"/*.c "$work"/*.c -lwayland-client -lm

  sha256sum <"$work/cutecursor" >"$work/sum"
  mv -fT "$work/sum" "$binary.sum"
  mv -fT "$work/cutecursor" "$binary"
  # What older versions left, or a run that was cut short.
  find "$cache" -maxdepth 1 -type f -regex '.*/cutecursor-[0-9a-f]+\(\.sum\)?' ! -name "cutecursor-$version*" -delete
  find "$cache" -maxdepth 1 -type d -name 'building.??????' -mmin +60 -exec rm -r {} +
fi
