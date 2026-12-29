#!/bin/bash
# Gives an animal its colors and draws it at one size. Prints the finished sheet: its
# drawings one after the other, in raw premultiplied BGRA, ready to map into memory.
#   dye.sh <animal> <pixels> <color>=<color>...
# A drawing is so many pixels wide and high. Each placeholder color of the animal
# (see Coats.js) is replaced by another, both as six hexadecimal digits.
# Only the look in use is kept.
set -euo pipefail

columns=12  # of the sheet, as tools/draw.py lays it out

fail() {
  echo "dye.sh: $*" >&2
  exit 1
}

here=$(dirname "$(readlink -f "$0")")
source "$here/own.sh"
animal=${1:-} pixels=${2:-}
[[ $animal =~ ^[a-z]+$ && -f $here/assets/$animal.svg.xz ]] || fail "no such animal: $animal"
[[ $pixels =~ ^[1-9][0-9]{1,3}$ ]] || fail "not a size: $pixels"
swaps=""
for swap in "${@:3}"; do
  [[ $swap =~ ^([0-9a-f]{6})=([0-9a-f]{6})$ ]] || fail "not two colors: $swap"
  swaps+="s/#${BASH_REMATCH[1]}/#=${BASH_REMATCH[2]}/g;"  # marked, so that no later swap takes it for its own
done
swaps+="s/#=/#/g"

drawings="$here/assets/$animal.svg.xz"
cache="${XDG_CACHE_HOME:-$HOME/.cache}/cutecursor"
look=$({ cat "$0" "$drawings"; echo "$pixels $swaps"; } | sha256sum | cut -c1-16)
sheet="$cache/pet-$look.bgra"

own_folder "$cache"
chmod 700 "$cache"
if ! { own_file "$sheet" && [[ -s $sheet ]]; }; then
  find "$cache" -maxdepth 1 -name 'drawing.*' -mmin +60 -delete  # left by a run that was cut short
  new=$(mktemp "$cache/drawing.XXXXXX")
  trap 'rm -f "$new"' EXIT
  # Wayland wants see-through pixels already darkened: the animal over black, with its own alpha.
  xz -dc "$drawings" | sed "$swaps" | rsvg-convert -w $((pixels * columns)) |
    magick png:- \( +clone -background black -alpha remove \) +swap -compose copy-alpha -composite \
      -crop "${pixels}x$pixels" +repage -depth 8 bgra:- >"$new"
  mv -fT "$new" "$sheet"
  find "$cache" -maxdepth 1 -name 'pet-*.bgra' ! -type d ! -name "pet-$look.bgra" -delete
fi
printf %s "$sheet"
