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

if [[ ${1:-} == start ]]; then
  if ! sealed "$binary"; then
    echo "it is not the pet that was built" >&2
    exit 1
  fi
  # Not by its name, which could come to mean another file: this is the one that was checked.
  exec -a cutecursor "/proc/self/fd/$opened" "${@:2}"
fi

if ! sealed "$binary"; then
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

  keep "$work/cutecursor" "$binary"
  tidy "$binary" cutecursor
fi
