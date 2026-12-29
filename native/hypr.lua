-- Runs inside Hyprland while the pet is out. It is loaded over Hyprland's own
-- socket, so none of your configuration is touched. It
--   * reports clicks, without swallowing them;
--   * reports the first movement after a rest, so the pet never has to look;
--   * says when the workspace changes, and then when the mouse, rather than
--     Hyprland, moves the pointer;
--   * says when a fullscreen window should have the screen to itself;
--   * cleans up after itself should the pet be gone.
-- What it says are events on Hyprland's event socket, "cutecursor <what> <x> <y>".
if cutecursor then cutecursor.off() end

local c = {
  pid = 0,
  binds = {}, events = {},
  switches = {},    -- the rest of what is set here: it can be switched off, but not removed
  full = false,     -- a fullscreen window has the screen
  hidden = false,   -- the pet takes the place of the pointer
  unseen = false,   -- the pointer was hidden before that, by your own choice
  away = false,     -- the workspace changed, and the mouse hasn't moved since
  settling = 0,     -- looks at the pointer that don't count yet, see c.leave
  x = 0, y = 0,     -- where the pointer was at rest
}
cutecursor = c

local function say(what, x, y)
  hl.dispatch(hl.dsp.event(string.format("cutecursor %s %d %d", what, math.floor(x or 0), math.floor(y or 0))))
end

local function switch(thing)
  c.switches[#c.switches + 1] = thing
  return thing
end

local function show_pointer(visible)
  hl.config({ cursor = { invisible = not visible or c.unseen } })
end

-- ------------------------------------------------------------------ going

-- Comes first, so that nothing stays behind should Hyprland refuse any of the rest.
function c.off()
  for _, bind in ipairs(c.binds) do bind:remove() end
  for _, event in ipairs(c.events) do event:remove() end
  for _, thing in ipairs(c.switches) do thing:set_enabled(false) end
  if c.hidden then show_pointer(true) end
  cutecursor = nil
end

local function pet_is_there()
  local process = io.open("/proc/" .. c.pid .. "/comm")
  if not process then return false end
  local name = process:read("l")
  process:close()
  return name == "cutecursor"
end

switch(hl.timer(function()
  if not pet_is_there() then c.off() end
end, { timeout = 5000, type = "repeat" }))

switch(hl.layer_rule({ name = "cutecursor", match = { namespace = "^cutecursor$" }, no_anim = true }))

-- ------------------------------------------------------------------ clicks

for _, modifier in ipairs({ "", "SHIFT + ", "CTRL + " }) do
  for _, button in ipairs({ "mouse:272", "mouse:273" }) do
    c.binds[#c.binds + 1] = hl.bind(modifier .. button, function()
      local pointer = not c.full and hl.get_cursor_pos()
      if not pointer then return end
      c.away = false
      say("click", pointer.x, pointer.y)
    end, { non_consuming = true })
  end
end

-- ------------------------------------------------------------------ movement

c.watch = switch(hl.timer(function()
  local pointer = hl.get_cursor_pos()
  if not pointer then return end
  if c.settling > 0 then
    c.settling = c.settling - 1
    c.x, c.y = pointer.x, pointer.y
  elseif math.abs(pointer.x - c.x) + math.abs(pointer.y - c.y) > 2 then
    c.watch:set_enabled(false)
    c.away = false
    say("move", pointer.x, pointer.y)
  end
end, { timeout = 80, type = "repeat" }))
c.watch:set_enabled(false)

-- Called as the pet settles: from here on, tell it of movement.
function c.rest(x, y)
  if c.away then return end
  c.x, c.y = x, y
  c.watch:set_enabled(not c.full)
end

-- Another workspace: the pet stays out of sight until the mouse moves. Hyprland
-- itself puts the pointer in the middle of the workspace, or of the window it
-- focuses there, so where it is during the first moments counts for nothing.
function c.leave()
  c.away = true
  c.settling = 3
  c.watch:set_enabled(not c.full)
  say("leave")
end

-- ------------------------------------------------------------------ the pointer, and fullscreen

-- For "only the pet": no pointer for as long as the pet shows.
function c.hide(hidden)
  if hidden and not c.hidden then c.unseen = hl.get_config("cursor.invisible") == true end
  if hidden or c.hidden then show_pointer(not hidden or c.full) end
  c.hidden = hidden
end

local function check_fullscreen()
  local workspace = hl.get_active_workspace()
  local full = workspace ~= nil and workspace.has_fullscreen and workspace.fullscreen_mode ~= 1  -- 1 is maximized
  if full == c.full then return end
  c.full = full
  c.watch:set_enabled(c.away and not full)
  if c.hidden then show_pointer(full) end
  say("full", full and 1 or 0)
end

local function on(event, callback) c.events[#c.events + 1] = hl.on(event, callback) end

on("workspace.active", c.leave)
on("window.active", function()
  if c.away then c.settling = math.max(c.settling, 2) end
end)
for _, event in ipairs({ "window.fullscreen", "window.active", "window.close", "workspace.active", "monitor.focused" }) do
  on(event, check_fullscreen)
end

-- ------------------------------------------------------------------ coming

-- The pet calls this as soon as the file is loaded.
return function(pid, hidden, away)
  c.pid = pid
  c.hide(hidden)
  if away then c.leave() end
  check_fullscreen()
end
