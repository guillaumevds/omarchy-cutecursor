#!/bin/bash
# pointer.sh, with stand-ins for Hyprland and the desktop settings: tests/pointer.sh
set -euo pipefail
root=$(dirname "$(dirname "$(readlink -f "$0")")")
work=$(mktemp -d)
trap 'rm -r "${work:?}"' EXIT

mkdir "$work/bin"
cat >"$work/bin/hyprctl" <<'END'
#!/bin/bash
sleep 0.02
echo "$2" >"$DESK/theme"
echo "$2 $3" >>"$DESK/log"
END
cat >"$work/bin/gsettings" <<'END'
#!/bin/bash
echo "'$(<"$DESK/theme")'"
END
chmod +x "$work"/bin/*
export PATH="$work/bin:$PATH" DESK="$work" HOME="$work/home" XDG_RUNTIME_DIR="$work"
unset XDG_DATA_HOME XDG_STATE_HOME HYPRCURSOR_THEME XCURSOR_THEME HYPRCURSOR_SIZE XCURSOR_SIZE
state="$HOME/.local/state/cutecursor"

swap() { bash -c "$(<"$root/pointer.sh")" pointer.sh "$@"; }  # the way native/main.c does
check() {
  [[ $2 == "$3" ]] && return
  echo "  FAILED $1: $2, not $3"
  exit 1
}

echo "puts the dot on, and gives back the pointer you had"
echo "My 'odd' theme" | tr -d "'" >"$work/theme"
swap laser "$root"
check "the dot" "$(<"$work/theme")" "CuteCursor"
theme="$HOME/.local/share/icons/CuteCursor"
cmp "$root/cursors/index.theme" "$theme/index.theme"
for name in default left_ptr arrow; do cmp "$root/cursors/default.xcursor" "$theme/cursors/$name"; done
for name in pointer hand1 hand2; do cmp "$root/cursors/pointer.xcursor" "$theme/cursors/$name"; done
swap laser "$root"
swap restore
check "the pointer" "$(<"$work/theme")" "My odd theme"
[[ ! -e $state ]] || check "what is left" "$(ls -A "$state")" "nothing"

echo "touches nothing that isn't its own"
echo "Another" >"$work/theme"
swap restore
check "the pointer" "$(<"$work/theme")" "Another"

echo "keeps the pointer you had when the last pet never got to give it back"
swap laser "$root"
HYPRCURSOR_THEME=Other swap laser "$root"
swap restore
check "the pointer" "$(<"$work/theme")" "Another"

echo "never remembers the dot itself"
echo "CuteCursor" >"$work/theme"
swap laser "$root"
swap restore
check "the pointer" "$(<"$work/theme")" "default"

echo "goes by the size and theme Hyprland was started with"
HYPRCURSOR_THEME=Big HYPRCURSOR_SIZE=48 swap laser "$root"
HYPRCURSOR_SIZE=48 swap restore
check "what was asked" "$(tail -2 "$work/log" | paste -sd,)" "CuteCursor 48,Big 48"

echo "takes turns"
echo "Mine" >"$work/theme"
exec 8>"$work/cutecursor.lock"
flock 8
swap laser "$root" 8>&- &
sleep 0.3
check "while another is busy" "$(<"$work/theme")" "Mine"
exec 8>&-
wait
check "after that" "$(<"$work/theme")" "CuteCursor"
for _ in 1 2 3 4 5; do
  swap laser "$root" &
  swap restore &
done
wait
swap restore
check "the pointer" "$(<"$work/theme")" "Mine"
