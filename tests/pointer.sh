#!/bin/bash
# pointer.sh, with stand-ins for Hyprland and the desktop settings: tests/pointer.sh
set -euo pipefail
root=$(dirname "$(dirname "$(readlink -f "$0")")")
work=$(mktemp -d -p "$XDG_RUNTIME_DIR")
mkdir "$work/bin" "$work/desk"
export PATH="$work/bin:$PATH" DESK="$work/desk" HOME="$work/home" XDG_RUNTIME_DIR="$work" HYPRLAND_INSTANCE_SIGNATURE=one
unset XDG_DATA_HOME XDG_STATE_HOME HYPRCURSOR_THEME XCURSOR_THEME HYPRCURSOR_SIZE XCURSOR_SIZE
remembered="$work/cutecursor-one.pointer"

# The desk has what Hyprland shows, what the desktop settings say, whether Hyprland
# keeps those up to date, and whether it is there at all.
cat >"$work/bin/hyprctl" <<'END'
#!/bin/bash
sleep 0.02
[[ -e $DESK/hyprland ]] || exit 3
if [[ -s $DESK/stuck ]]; then sed -i 1d "$DESK/stuck"; exit 6; fi
[[ ! -e $DESK/silent ]] || exec sleep 60
case $1 in
getoption) echo "bool: $(<"$DESK/synced")"; echo "set: true" ;;
setcursor)
  echo "$2 $3" >"$DESK/shown"
  [[ $(<"$DESK/synced") == false ]] || cp "$DESK/shown" "$DESK/settings"
  ;;
esac
END
cat >"$work/bin/gsettings" <<'END'
#!/bin/bash
[[ ! -e $DESK/silent && ! -e $DESK/mute ]] || exec sleep 60
size=$(sed 's/.* //' "$DESK/settings") theme=$(sed 's/ [^ ]*$//' "$DESK/settings")
case "$1 $3" in
"get cursor-theme") if [[ $theme == *\'* ]]; then echo "\"$theme\""; else echo "'$theme'"; fi ;;
"get cursor-size") echo "$size" ;;
"set cursor-theme") echo "$4 $size" >"$DESK/settings" ;;
"set cursor-size") echo "$theme $4" >"$DESK/settings" ;;
esac
END
chmod +x "$work"/bin/*

# Programs that go by the name of a pet, for the pointer to belong to.
cp "$(command -v sleep)" "$work/bin/cutecursor"
cutecursor 300 &
one=$!
cutecursor 300 &
two=$!
trap 'kill "$one" "$two" 2>/dev/null || true; rm -r "${work:?}"' EXIT

desk() { touch "$DESK/hyprland"; echo true >"$DESK/synced"; echo "$*" | tee "$DESK/shown" >"$DESK/settings"; }
hurry=""  # or what makes it less patient, so that we needn't be
swap() { bash -c "$(cat "$root/own.sh" "$root/pointer.sh" | sed "$hurry")" pointer.sh "$1" "$root" "${2:-$one}"; }  # the way native/main.c does
check() {
  [[ $2 == "$3" ]] && return
  echo "  FAILED $1: $2, not $3"
  exit 1
}
shows() { check "$1" "$(<"$DESK/shown"), $(<"$DESK/settings")" "$2, ${3:-$2}"; }

echo "puts the dot on, and gives back the pointer you had"
desk "My odd theme 32"
swap laser
shows "the dot" "CuteCursor 32"
theme="$HOME/.local/share/icons/CuteCursor"
cmp "$root/cursors/index.theme" "$theme/index.theme"
for name in default left_ptr arrow; do cmp "$root/cursors/default.xcursor" "$theme/cursors/$name"; done
for name in pointer hand1 hand2; do cmp "$root/cursors/pointer.xcursor" "$theme/cursors/$name"; done
swap laser
swap restore
shows "the pointer" "My odd theme 32"
[[ ! -e $remembered ]] || check "what is left" "$(<"$remembered")" "nothing"

echo "touches nothing that isn't its own"
desk "Another 24"
swap restore
shows "the pointer" "Another 24"
swap laser
desk "Chosen meanwhile 40"
swap restore
shows "the pointer" "Chosen meanwhile 40"
[[ ! -e $remembered ]] || check "what is left" "$(<"$remembered")" "nothing"

echo "keeps the pointer you had when the last pet never got to give it back"
desk "Another 24"
swap laser 1
swap laser
swap restore
shows "the pointer" "Another 24"
swap laser 1
swap restore
shows "the pointer" "Another 24"

echo "leaves it to the newer pet when the older one goes last"
swap laser "$one"
swap laser "$two"
swap restore "$one"
shows "the dot" "CuteCursor 24"
swap restore "$two"
shows "the pointer" "Another 24"
swap laser "$one"
swap restore "$two"
shows "the dot" "CuteCursor 24"
swap restore "$one"
shows "the pointer" "Another 24"

echo "keeps two desktops apart"
swap laser
echo "Other 32" | tee "$DESK/shown" >"$DESK/settings"
HYPRLAND_INSTANCE_SIGNATURE=two swap laser "$two"
swap restore
shows "the pointer of the one" "Another 24"
echo "CuteCursor 32" | tee "$DESK/shown" >"$DESK/settings"
HYPRLAND_INSTANCE_SIGNATURE=two swap restore "$two"
shows "the pointer of the other" "Other 32"

echo "never remembers the dot itself"
desk "CuteCursor 24"
swap laser
swap restore
shows "the pointer" "default 24"

echo "goes by what Hyprland was started with if it doesn't say what it shows"
desk "Theme of the settings 20"
echo false >"$DESK/synced"
HYPRCURSOR_THEME=Big HYPRCURSOR_SIZE=48 swap laser
shows "the dot" "CuteCursor 48" "Theme of the settings 20"
HYPRCURSOR_THEME=Big HYPRCURSOR_SIZE=48 swap laser
swap restore
shows "the pointer" "Big 48" "Theme of the settings 20"

echo "leaves no trace in the desktop settings when Hyprland went first"
desk "Mine 30"
swap laser
rm "$DESK/hyprland"
swap restore
check "the settings" "$(<"$DESK/settings")" "Mine 30"
desk "Mine 30"
swap laser
swap restore
shows "the pointer" "Mine 30"

echo "keeps asking while Hyprland is stuck"
seq 3 >"$DESK/stuck"
swap laser
shows "the dot" "CuteCursor 30"
seq 4 >"$DESK/stuck"
swap restore
shows "the pointer" "Mine 30"
swap laser
seq 99 >"$DESK/stuck"
swap restore
shows "still stuck, so still the dot" "CuteCursor 30"
rm "$DESK/stuck"
swap restore
shows "the pointer" "Mine 30"

echo "goes on without programs that never answer"
swap laser
hurry="s/^patience=8 /patience=0.3 /; s/8 \* patience/1/"
touch "$DESK/silent"
SECONDS=0
swap laser || check "what it says of it" "$?" 6
swap restore
((SECONDS < 15)) || check "it waits" "$SECONDS s" "a few"
rm "$DESK/silent"
shows "still the dot" "CuteCursor 30"
swap restore
shows "the pointer" "Mine 30"
swap laser
touch "$DESK/mute"
swap restore
rm "$DESK/mute"
shows "the pointer" "Mine 30"
touch "$DESK/silent"
if swap laser 2>/dev/null; then check "without knowing what you had" "it went on" "it stopped"; fi
rm "$DESK/silent"
shows "the pointer" "Mine 30"
[[ ! -e $remembered ]] || check "what is left" "$(<"$remembered")" "nothing"
exec 8>"$work/cutecursor-one.lock"
flock 8
if swap laser 8>&- 2>/dev/null; then check "with another that never ends" "it went on" "it stopped"; fi
exec 8>&-
hurry=""
shows "the pointer" "Mine 30"
desk "It's mine 30"
swap laser
swap restore
shows "a theme with a quote in its name" "It's mine 30"

echo "takes turns"
desk "Mine 24"
exec 8>"$work/cutecursor-one.lock"
flock 8
swap laser 8>&- &
waiting=$!
sleep 0.3
shows "while another is busy" "Mine 24"
exec 8>&-
wait "$waiting"
shows "after that" "CuteCursor 24"
for _ in 1 2 3 4 5; do
  swap laser &
  busy+=("$!")
  swap restore &
  busy+=("$!")
done
wait "${busy[@]}"
swap restore
shows "the pointer" "Mine 24"
