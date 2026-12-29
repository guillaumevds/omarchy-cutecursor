#!/bin/bash
# That nothing is written, deleted or started that isn't the pet's own: tests/own.sh
# Every place it uses gets something of yours in it first. Afterwards all of that has
# to be exactly as it was.
#   tests/own.sh           everything, side by side
#   tests/own.sh <part>    one part: see below
set -euo pipefail
root=$(dirname "$(dirname "$(readlink -f "$0")")")
parts=(folders files places program tidiness limits)
if ((!$#)); then
  for part in "${parts[@]}"; do "$0" "$part" & running+=("$!"); done
  for process in "${running[@]}"; do wait "$process" || failed=1; done
  exit "${failed:-0}"
fi
work=$(mktemp -d -p "$XDG_RUNTIME_DIR")  # as /tmp is no place for a pet
trap 'kill $(jobs -p) 2>/dev/null || true; chmod -R u+rwX "$work"; rm -r "${work:?}"' EXIT
mkdir "$work/bin"
cat >"$work/bin/hyprctl" <<'END'
#!/bin/bash
[[ $1 != getoption ]] || echo "bool: true"
[[ $1 != setcursor ]] || echo "$*" >>"$SHOWN"
END
cat >"$work/bin/gsettings" <<'END'
#!/bin/bash
echo "Mine"
END
chmod +x "$work"/bin/*
export PATH="$work/bin:$PATH" SHOWN="$work/shown"
export HYPRLAND_INSTANCE_SIGNATURE=test
unset XDG_CACHE_HOME XDG_DATA_HOME XDG_STATE_HOME WAYLAND_DISPLAY

fail() {
  echo "  FAILED $*"
  exit 1
}

fresh() {  # a home with nothing in it yet
  rm -rf "${work:?}/home" "${work:?}/run" "$SHOWN"
  export HOME="$work/home" XDG_RUNTIME_DIR="$work/run"
  mkdir "$HOME"
  mkdir -m 700 "$XDG_RUNTIME_DIR"
  cache="$HOME/.cache/omarchy-cutecursor" dot="$HOME/.local/share/icons/CuteCursor"
  remembered="$XDG_RUNTIME_DIR/cutecursor-test.pointer" lock="$XDG_RUNTIME_DIR/cutecursor-test.lock"
}

# Names, kinds, permissions, times and contents.
picture() { (cd "$work" && find "$@" -printf '%p %y %m %i %l' \( -type d -printf '\n' -o -printf ' %T@\n' \) | sort; cd "$work" && find "$@" -type f -exec sha256sum {} + | sort); }

build() { "$root/native/build.sh"; }
start() { "$root/native/build.sh" start; }
dye() { "$root/dye.sh" cat 24 010102=ff0000; }
pointer() { bash -c "$(cat "$root/own.sh" "$root/pointer.sh")" pointer.sh "$1" "$root" "${2:-1}"; }

refuses() {  # <what> <command...>: that it stops, says why, and leaves everything as it is
  local what=$1 before
  shift
  [[ -e $lock || -L $lock ]] || : >"$lock"  # the one thing it may add
  before=$(picture home run)
  if timeout 20 "$@" >"$work/said" 2>&1; then fail "$what: $* went on"; fi
  grep -qE "left alone|not safe|nothing below it is safe|not the pet" "$work/said" || fail "$what: $* says $(<"$work/said")"
  diff <(echo "$before") <(picture home run) >"$work/changed" || fail "$what: $* changed $(<"$work/changed")"
  [[ ! -e $SHOWN ]] || fail "$what: $* put the dot on"
}
export -f build start dye pointer
export root

yours() {  # fills a folder with files of yours, by all the names that the pet gives its own
  local name
  mkdir -p "$1"
  for name in cutecursor-0123456789abcdef cutecursor-0123456789abcdef.sum cutecursor-old pet-0123456789abcdef.bgra pet-cat.bgra \
    new.abcdef new.notes drawing.abcdef drawing.mine previous-pointer index.theme sub/new.notes cursors/default cursors/new.notes \
    cursors/pointer cursors/arrow building.abcdef/thesis; do
    mkdir -p "$(dirname "$1/$name")"
    echo "dear to me: $name" >"$1/$name"
  done
  find "$1" -exec touch -h -d "3 days ago" {} +
}

folders() {
  echo "leaves folders of yours alone, whatever is in them"
  fresh
  yours "$cache"
  yours "$dot"
  for what in build start dye "pointer laser"; do refuses "folders of yours" bash -c "$what"; done
  for missing in index.theme cursors/default; do  # a theme like it, but for one file
    fresh
    pointer laser
    rm "$SHOWN" "$dot/$missing"
    echo "dear to me" >"$dot/new.notes"
    refuses "a theme without $missing" bash -c "pointer laser"
    echo "dear to me" >"$dot/$missing"
    refuses "a theme with another $missing" bash -c "pointer laser"
  done
  for open in "$dot" "$dot/cursors" "$dot/cursors/default" "$remembered"; do  # its own, but others can write there
    fresh
    pointer laser
    rm "$SHOWN"
    chmod go+w "$open"
    refuses "$open open to others" bash -c "pointer laser"
  done
  fresh
  mkdir -p "$cache"
  echo "Signature: 8a477f597d28d172789f06886806bc55" >"$cache/CACHEDIR.TAG"
  echo "dear to me" >"$cache/pet-0123456789abcdef.bgra"
  for what in build start dye; do refuses "another program's cache" bash -c "$what"; done
}

files() {
  echo "leaves files, links and pipes of yours alone"
  for spot in cache dot cursors remembered lock; do
    for kind in file link folder dangling pipe; do
      fresh
      if [[ $spot == cursors ]]; then pointer laser; mv "$dot/cursors" "$HOME/cursors"; rm "$SHOWN" "$remembered"; place="$dot/cursors"; else place=${!spot}; fi
      mkdir -p "$(dirname "$place")"
      yours "$HOME/mine"
      case $kind in
      file) echo "dear to me" >"$place" ;;
      link) ln -s "$HOME/mine/new.notes" "$place" ;;
      folder) ln -s "$HOME/mine" "$place" ;;
      dangling) ln -s "$HOME/nowhere" "$place" ;;
      pipe) mkfifo "$place" ;;
      esac
      [[ $spot == lock && $kind == file ]] && continue  # is opened, but never written
      if [[ $spot == cache ]]; then for what in build start dye; do refuses "a $kind as $spot" bash -c "$what"; done
      else refuses "a $kind as $spot" bash -c "pointer laser"; fi
      [[ $spot == remembered ]] || continue
      before=$(picture home run)
      timeout 5 bash -c "pointer restore" || fail "a $kind as $spot: it does not get past it"
      [[ $(picture home run | grep -vF "${lock##*/}") == "$(grep -vF "${lock##*/}" <<<"$before")" && ! -e $SHOWN ]] || fail "a $kind as $spot: undone, though not ours"
    done
  done
}

places() {
  echo "uses no place where others can put things"
  fresh
  build
  mv "$HOME/.cache" "$work/built"
  for open in "$work/home" "$work/home/.cache" "$work/home/.local/share" "$work/home/.local/share/icons" "$work/run"; do
    for mode in 777 775 757 1777; do
      fresh
      mkdir -p "$HOME/.local/share/icons"
      cp -a "$work/built" "$HOME/.cache"
      chmod "$mode" "$open"
      case $open in
      */run) refuses "$open open to others" bash -c "pointer laser" ;;
      */.local*) refuses "$open open to others" bash -c "pointer laser" ;;
      *) for what in build start dye; do refuses "$open open to others" bash -c "$what"; done ;;
      esac
    done
  done
  fresh
  mkdir -p "$work/open/deep/cache"  # a link there doesn't hide it
  chmod 777 "$work/open"
  ln -s "$work/open/deep/cache" "$HOME/.cache"
  for what in build start dye; do refuses "a link to an open place" bash -c "$what"; done
  XDG_CACHE_HOME=/tmp refuses "a place for everyone" bash -c build
  chmod 755 "$work/open"  # but it does no harm by itself
  build || fail "it does not build behind a link"
  cat >"$work/bin/stat" <<'END'
#!/bin/bash
if [[ ${*: -1} == "$HOME" ]]; then echo "12345 755"; else exec /usr/bin/stat "$@"; fi
END
  chmod +x "$work/bin/stat"  # says that your home is someone else's
  fresh
  for what in build start dye "pointer laser"; do refuses "someone else's folder" bash -c "$what"; done
  rm "$work/bin/stat"
}

program() {
  echo "starts nothing but the pet that was built"
  usage="usage: cutecursor <plugin folder>"
  fresh
  build
  binary=$(ls "$cache"/cutecursor-*[0-9a-f])
  [[ $(start 2>&1 || true) == "$usage" ]] || fail "it does not start: $(start 2>&1)"
  printf '#!/bin/sh\necho started >>"%s"\n' "$work/started" >"$work/planted"
  chmod +x "$work/planted"
  cp "$binary" "$work/good"
  for kind in cp "ln -s"; do
    rm "$binary"
    $kind "$work/planted" "$binary"
    refuses "a planted program" bash -c start
  done
  rm "$binary"
  cp "$work/good" "$binary"
  rm "$binary.sum"
  refuses "one without a checksum" bash -c start
  build
  (while :; do  # another takes its place, and back, as fast as it goes
    cp "$work/planted" "$cache/next" && mv -f "$cache/next" "$binary"
    cp "$work/good" "$cache/next" && mv -f "$cache/next" "$binary"
  done) &
  swapping=$!
  good=0 refused=0
  for _ in $(seq 300); do
    said=$(start 2>&1 || true)
    case $said in
    "$usage") good=$((good + 1)) ;;
    *"not the pet that was built"*) refused=$((refused + 1)) ;;
    *) fail "it says $said" ;;
    esac
  done
  kill "$swapping"
  wait "$swapping" 2>/dev/null || true
  [[ ! -e $work/started ]] || fail "it started another program, $(wc -l <"$work/started") times"
  ((good > 0 && refused > 0)) || fail "this proved nothing: $good good, $refused refused"
  echo "  of 300 starts with another program changing places with it, $good were the pet and $refused were refused"
}

tidiness() {
  echo "makes what it needs in an empty home, and tidies up only what is its own"
  fresh
  build
  old=$(ls "$cache"/cutecursor-*[0-9a-f])
  first=$(dye)
  mine=(cutecursor-0123456789abcdef cutecursor-0123456789abcdef.sum cutecursor-notes pet-mine.bgra pet-mine.bgra.sum drawing.abcdef building.abcdef/thesis)
  for name in "${mine[@]}"; do
    mkdir -p "$(dirname "$cache/$name")"
    echo "dear to me" >"$cache/$name"
  done
  find "$cache" -mindepth 1 -exec touch -d "3 days ago" {} +
  cp "$old" "$cache/cutecursor-aaaaaaaaaaaaaaaa"  # an older version
  cp "$old.sum" "$cache/cutecursor-aaaaaaaaaaaaaaaa.sum"
  cp "$first" "$cache/pet-bbbbbbbbbbbbbbbb.bgra"  # and an older look, that somebody wrote in
  cp "$first.sum" "$cache/pet-bbbbbbbbbbbbbbbb.bgra.sum"
  echo "dear to me" >>"$cache/pet-bbbbbbbbbbbbbbbb.bgra"
  rm "$old"
  build
  second=$("$root/dye.sh" cat 24 010102=00ff00)
  [[ -x $old && -s $second && ! -e $first && ! -e $first.sum && ! -e $cache/cutecursor-aaaaaaaaaaaaaaaa ]] || fail "left: $(ls "$cache")"
  for name in "${mine[@]}"; do [[ $(<"$cache/$name") == "dear to me" ]] || fail "it tidied up $name"; done
  [[ $(tail -n 1 "$cache/pet-bbbbbbbbbbbbbbbb.bgra" | tail -c 11) == "dear to me" ]] || fail "it tidied up a drawing that was changed"
  good=$(sha256sum <"$second")
  truncate -s 1000 "$second"
  [[ $("$root/dye.sh" cat 24 010102=00ff00) == "$second" && $(sha256sum <"$second") == "$good" ]] || fail "it keeps half a drawing"
  [[ $(stat -c %a "$cache") == 700 ]] || fail "others can get at the cache"
  pointer laser
  [[ $(<"$SHOWN") == "setcursor CuteCursor "* ]] || fail "no dot"
  echo "dear to me" >"$dot/new.notes"
  before=$(picture home)
  pointer laser
  [[ $(picture home) == "$before" ]] || fail "it changed a theme that is there"
  pointer restore
  [[ $(picture home) == "$before" && ! -e $remembered ]] || fail "it left $(ls -A "$XDG_RUNTIME_DIR")"
}

limits() {
  echo "is not held up by something huge, nor by half a file"
  fresh
  build
  pointer laser
  rm "$SHOWN"
  binary=$(ls "$cache"/cutecursor-*[0-9a-f])
  cp "$remembered" "$work/whole"
  huge() {  # <file> <command>: 20 GB, all holes, so it takes no room
    truncate -s 20G "$1"
    if (ulimit -v 200000; timeout 5 bash -c "$2" >"$work/said" 2>&1); then fail "with a huge $1, $2 went on"; fi
    grep -qE "left alone|not the pet" "$work/said" || fail "with a huge $1, $2 says $(<"$work/said")"
    [[ $(stat -c %s "$1") == 21474836480 ]] || fail "$2 changed a huge $1"
    : >"$1"
  }
  huge "$binary.sum" start
  huge "$cache/CACHEDIR.TAG" start
  huge "$remembered" "pointer laser"
  title=$(head -n 1 "$work/whole")
  for content in "" "$title" "$title\nMine\n24\n" "$title\n\n24\n1\n" "$title\nMine\nbig\n1\n" "$title\nMine\n24\n1\nand more\n" "$title\nMi\tne\n24\n1\n" "Another title\nMine\n24\n1\n"; do
    printf "%b" "$content" >"$remembered"
    refuses "half a file" bash -c "pointer laser"
    before=$(picture home run)
    pointer restore
    [[ $(picture home run) == "$before" && ! -e $SHOWN ]] || fail "it restores half a file"
  done
}

[[ " ${parts[*]} " == *" $1 "* ]] || fail "there is no $1; there is ${parts[*]}"
"$1"
