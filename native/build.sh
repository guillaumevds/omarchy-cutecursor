#!/bin/bash
# Builds the pet, once per version of its source, and prints where it is.
# It is only used again if it is still the very file that was built here.
# Everything it needs comes with Omarchy: base-devel and wayland.
set -euo pipefail

here=$(dirname "$(readlink -f "$0")")
# shellcheck source=own.sh
source "$here/../own.sh"
cache="${XDG_CACHE_HOME:-$HOME/.cache}/cutecursor"
version=$(cat "$here"/build.sh "$here"/*.[ch] "$here"/protocol/*.xml | sha256sum | cut -c1-16)
binary="$cache/cutecursor-$version"

checksum() { sha256sum <"$1" | cut -d' ' -f1; }
as_built() { own_file "$binary" && own_file "$binary.sum" && [[ -x $binary && $(checksum "$binary") == "$(<"$binary.sum")" ]]; }

own_folder "$cache"
chmod 700 "$cache"
if ! as_built; then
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

  checksum "$work/cutecursor" >"$work/sum"
  mv -fT "$work/sum" "$binary.sum"
  mv -fT "$work/cutecursor" "$binary"
  find "$cache" -maxdepth 1 -name 'cutecursor-*' ! -type d ! -name "cutecursor-$version*" -delete  # older versions
  find "$cache" -maxdepth 1 -name 'building.*' -mmin +60 -exec rm -r {} +  # left by a run that was cut short
fi
printf %s "$binary"
