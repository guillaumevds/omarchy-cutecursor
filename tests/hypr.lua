-- Runs native/hypr.lua against a stand-in for Hyprland: lua tests/hypr.lua
local said, bound, listening, timers, rules, settings, pointer, workspace, process, refused

local function count(list)
  local n = 0
  for _ in pairs(list) do n = n + 1 end
  return n
end

local function start()
  said, bound, listening, timers, rules, settings, refused = {}, {}, {}, {}, {}, {}, nil
  pointer, workspace, process = { x = 10.6, y = 20 }, { has_fullscreen = false, fullscreen_mode = 0 }, "cutecursor"
  cutecursor = nil
end

hl = {
  dsp = { event = function(data) return data end },
  dispatch = function(data) said[#said + 1] = data end,
  config = function(new) settings.invisible = new.cursor.invisible end,
  get_config = function(key) return assert(key == "cursor.invisible") and settings.invisible or false end,
  get_cursor_pos = function() return pointer end,
  get_active_workspace = function() return workspace end,
  layer_rule = function()
    local rule = { enabled = true }
    function rule:set_enabled(enabled) self.enabled = enabled end
    rules[#rules + 1] = rule
    return rule
  end,
  bind = function(keys, action, options)
    assert(options.non_consuming, "a click must still reach the window")
    assert(keys ~= refused, "no such button")
    bound[keys] = action
    return { remove = function() bound[keys] = nil end }
  end,
  on = function(event, action)
    local listener = { event = event, action = action }
    listening[listener] = true
    return { remove = function() listening[listener] = nil end }
  end,
  timer = function(action, options)
    local timer = { action = action, timeout = options.timeout, enabled = true }
    function timer:set_enabled(enabled) self.enabled = enabled end
    timers[#timers + 1] = timer
    return timer
  end,
}
io.open = function(path)  -- /proc/<pid>/comm
  if path == "/proc/0/comm" then return nil end  -- no pet yet
  assert(path == "/proc/42/comm", path)
  return process and { read = function() return process end, close = function() end } or nil
end

local function happens(event)
  for listener in pairs(listening) do if listener.event == event then listener.action() end end
end
local function pass(times)  -- so many turns of every timer
  for _ = 1, times or 1 do
    for _, timer in ipairs(timers) do if timer.enabled then timer.action() end end
  end
end
local function hear()
  local all = table.concat(said, "|")
  said = {}
  return all
end
local function check(what, got, wanted)
  if got == wanted then return end
  print(("  FAILED %s: %s, not %s"):format(what, tostring(got), tostring(wanted)))
  os.exit(1)
end

local folder = arg[0]:match("^(.*)/tests/") or "."
local function load_hooks(hidden, away) dofile(folder .. "/native/hypr.lua")(42, hidden, away) end

print("reports clicks, and lets them through")
start()
load_hooks(false, false)
bound["mouse:272"]()
bound["SHIFT + mouse:273"]()
check("two clicks", hear(), "cutecursor click 10 20|cutecursor click 10 20")
check("the pointer is left alone", settings.invisible, nil)

print("reports the first movement after a rest, once")
cutecursor.rest(10, 20)
pass(3)
check("no movement", hear(), "")
pointer = { x = 30, y = 20 }
pass(3)
check("movement", hear(), "cutecursor move 30 20")

print("waits for the mouse after a workspace switch")
happens("workspace.active")
pointer = { x = 640, y = 360 }
pass(3)
check("Hyprland moved it", hear(), "cutecursor leave 0 0")
cutecursor.rest(0, 0)
pass(2)
check("still away", hear(), "")
pointer = { x = 645, y = 360 }
pass(2)
check("the mouse moved it", hear(), "cutecursor move 645 360")

print("makes way for a fullscreen window, but not for a maximized one")
workspace = { has_fullscreen = true, fullscreen_mode = 1 }
happens("window.fullscreen")
check("maximized", hear(), "")
workspace = { has_fullscreen = true, fullscreen_mode = 2 }
happens("window.fullscreen")
bound["mouse:272"]()
pointer = { x = 1, y = 1 }
pass(2)
check("fullscreen", hear(), "cutecursor full 1 0")
workspace = nil
happens("workspace.active")
check("elsewhere", hear():gsub("cutecursor leave 0 0|?", ""):gsub("|$", ""), "cutecursor full 0 0")

print("hides the pointer only for as long as the pet stands in for it")
cutecursor.hide(true)
check("hidden", settings.invisible, true)
workspace = { has_fullscreen = true, fullscreen_mode = 2 }
happens("window.fullscreen")
check("fullscreen", settings.invisible, false)
workspace = nil
happens("window.close")
check("hidden again", settings.invisible, true)
cutecursor.off()
check("off", settings.invisible, false)

local function check_gone()
  local running, ruling = 0, 0
  for _, timer in ipairs(timers) do if timer.enabled then running = running + 1 end end
  for _, rule in ipairs(rules) do if rule.enabled then ruling = ruling + 1 end end
  check("binds", count(bound), 0)
  check("listeners", count(listening), 0)
  check("timers", running, 0)
  check("rules", ruling, 0)
  check("cutecursor", cutecursor, nil)
end

print("leaves nothing behind")
check_gone()

print("notices when the pet is gone, or something else has its number")
for _, now in ipairs({ false, "bash" }) do
  start()
  load_hooks(true, true)
  pass()
  check("the pet is there", cutecursor.pid, 42)
  process = now
  pass()
  check_gone()
  check("pointer", settings.invisible, false)
end

print("keeps a pointer hidden that you hid yourself")
start()
settings.invisible = true
load_hooks(true, false)
check("hidden", settings.invisible, true)
cutecursor.hide(true)
cutecursor.hide(false)
check("shown again", settings.invisible, true)
cutecursor.hide(true)
cutecursor.off()
check("off", settings.invisible, true)
check_gone()

print("cleans up by itself when Hyprland refuses half of it")
start()
refused = "SHIFT + mouse:273"
check("loaded", pcall(load_hooks, false, false), false)
check("some binds", count(bound) > 0, true)
pass()
check_gone()

print("takes over from hooks that were still there")
start()
load_hooks(false, false)
local first = cutecursor
load_hooks(false, false)
check("binds", count(bound), 6)
check("a new one", cutecursor ~= first, true)
cutecursor.off()
check_gone()
