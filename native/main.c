// CuteCursor's pet: a small program of its own, that the Omarchy shell starts.
//
//   cutecursor <plugin folder>
//
// It reads its settings from stdin, a line at a time, and leaves when stdin closes:
//   look <size> <cell> <sheet>   how big, and the sheet of drawings of <cell> pixels
//   pointer laser|arrow|pet      what the pointer is; "pet" makes it the pet itself
//   voice <animal>               whose: a folder in sounds/
//   volume <0..1>                of its voice; 0 for none
//   transparency <0..1>          of the pet
//   speak                        let it be heard
//
// Everything it changes on the desktop it puts back when it leaves: the hooks that
// hypr.lua sets in Hyprland, and the pointer.
//
// Where the CPU time goes, or rather doesn't: at rest the process sleeps in ppoll()
// until the pet's next frame, however far off. On the move it only shifts its
// window, and paints only when the drawing or the lean changes.
#include "brain.h"
#include "hyprland.h"
#include "lines.h"
#include "paint.h"
#include "run.h"
#include "screen.h"
#include "voice.h"
#include <fcntl.h>
#include <limits.h>
#include <math.h>
#include <poll.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/prctl.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

static const char *folder;         // the plugin's
static char hooks[4 * PATH_MAX];   // hypr.lua in it, as a Lua string
static char pointer_script[16384]; // pointer.sh in it, with own.sh before it

static Pet pet;
static Sheet sheet;
static unsigned opacity = 256;

static bool fullscreen;            // a window has the screen to itself
static bool away;                  // since a workspace switch, until the mouse moves

static volatile sig_atomic_t running = 1;
static void quit(int signal) { (void)signal; running = 0; }

static bool visible(void) { return sheet.pixels && !fullscreen && !away; }

static double now_ms(void) {
  struct timespec t;
  clock_gettime(CLOCK_MONOTONIC, &t);
  return (double)t.tv_sec * 1000 + (double)t.tv_nsec / 1e6;
}

static double chance(void) { return rand() / (RAND_MAX + 1.0); }

// ---------------------------------------------------------------- in Hyprland

// What it has been told.
static bool hooked;         // the hooks are there
static bool told_hidden;    // the pet stands in for the pointer
static bool told_rest;      // it watches for movement, so we needn't

// Calls a function of hypr.lua, provided the hooks there are still ours.
#define HOOKS_OF(call) "if cutecursor and cutecursor.pid == %d then cutecursor." call " end"
#define HOOK(call, ...) hypr_lua(HOOKS_OF(call), getpid(), __VA_ARGS__)

static const char *lua(bool value) { return value ? "true" : "false"; }

// Tells it whatever it doesn't know yet. False if something got lost, and has to be
// told again.
static bool tell_hyprland(void) {
  bool hidden = pet.attached && sheet.pixels;  // not before there is a pet to take its place
  if (!hooked) {
    hooked = hypr_lua("dofile(%s)(%d, %s, %s)", hooks, getpid(), lua(hidden), lua(away));
    if (!hooked) return false;
    told_hidden = hidden;
    told_rest = false;
  }
  if (told_hidden != hidden) {
    if (!HOOK("hide(%s)", lua(hidden))) return false;
    told_hidden = hidden;
  }
  if (pet.chasing) told_rest = false;
  else if (!told_rest && visible()) told_rest = HOOK("rest(%d, %d)", (int)pet.px, (int)pet.py);
  return told_rest || pet.chasing || !visible();
}

// ---------------------------------------------------------------- the laser dot

// Kept in memory: when the plugin is removed the scripts may be gone from the disk by
// the time the dot has to go too.
static void load_pointer_script(void) {
  static const char *const scripts[] = { "own.sh", "pointer.sh" };
  size_t length = 0;
  for (int i = 0; i < 2; i++) {
    char file[PATH_MAX];
    snprintf(file, sizeof file, "%s/%s", folder, scripts[i]);
    int fd = open(file, O_RDONLY | O_CLOEXEC);
    ssize_t n = fd < 0 ? -1 : read(fd, pointer_script + length, sizeof pointer_script - length);
    if (fd >= 0) close(fd);
    if (n <= 0 || (size_t)n >= sizeof pointer_script - length) {
      fprintf(stderr, "cannot read %s\n", file);
      pointer_script[0] = 0;
      return;
    }
    length += (size_t)n;
  }
  pointer_script[length] = 0;
}

// Swaps the arrow for a pet's dot, or back. One at a time, so the last word counts.
static pid_t set_dot(bool wanted, pid_t whose) {
  static pid_t swapping;
  char pid[12];
  if (!pointer_script[0]) return 0;
  snprintf(pid, sizeof pid, "%d", whose);
  run_wait(swapping);
  // It has some patience with a desktop that is stuck, but we don't wait for it forever.
  swapping = run((const char *const[]){ "timeout", "-k", "5", "150", "bash", "-c", pointer_script, "pointer.sh", wanted ? "laser" : "restore", folder, pid, NULL });
  return swapping;
}

// Undoes everything a pet changed on the desktop. What isn't its own is left alone.
static void put_back(pid_t whose) {
  hypr_lua(HOOKS_OF("off()"), whose);
  run_wait(set_dot(false, whose));
}

// ---------------------------------------------------------------- what we are told

static void follow(double x, double y) {
  Area on;
  if (screen_monitor_at(x, y, &on)) {
    pet.bx = on.x; pet.by = on.y; pet.bw = on.w; pet.bh = on.h;
    pet.frame_ms = 1000.0 / (on.hz >= 30 && on.hz < 60 ? on.hz : 60);
  }
  pet_pointer(&pet, x, y, now_ms());
}

static void set_look(int size, int cell, const char *file) {
  if (size < 16 || size > 512 || !sheet_open(&sheet, file, cell)) {
    fprintf(stderr, "not a sheet of %d pixel drawings: %s\n", cell, file);
    return;
  }
  pet.size = size;
  if (screen_resize(size, cell)) return;
  fprintf(stderr, "no memory for the pet\n");
  running = 0;
}

// A line from the shell.
static void command(char *line) {
  char *value = strchr(line, ' ');
  if (value) *value++ = 0;
  else value = line + strlen(line);

  int size, cell, at = 0;
  if (!strcmp(line, "look")) {
    if (sscanf(value, "%d %d %n", &size, &cell, &at) == 2 && at) set_look(size, cell, value + at);
  } else if (!strcmp(line, "pointer")) {
    pet.attached = !strcmp(value, "pet");
    set_dot(!strcmp(value, "laser"), getpid());
  } else if (!strcmp(line, "transparency")) opacity = (unsigned)lround(256 * (1 - fmax(0, fmin(0.9, atof(value)))));
  else if (!strcmp(line, "voice")) voice_of(folder, value);
  else if (!strcmp(line, "volume")) voice_volume(atof(value));
  else if (!strcmp(line, "speak")) voice_speak(pet.tired, now_ms());
  pet.chasing = true;  // have a look at once
}

// A line from Hyprland: most are not for us, those from hypr.lua are.
static void event(char *line) {
  char what[16];
  int x, y;
  if (!strncmp(line, "configreloaded>>", 16)) {  // which clears the hooks
    hooked = false;
    pet.chasing = true;
  }
  if (sscanf(line, "custom>>cutecursor %15s %d %d", what, &x, &y) != 3) return;

  if (!strcmp(what, "full")) {
    fullscreen = x == 1;
    told_rest = false;
    pet.chasing = true;
  } else if (!strcmp(what, "leave")) away = true;
  else if (!fullscreen) {  // a "move" or a "click"
    told_rest = false;
    follow(x, y);
    if (away) pet_return(&pet, now_ms());
    away = false;
    if (strcmp(what, "click") != 0) return;
    pet_click(&pet, x, y, now_ms());
    voice_speak(pet.tired, now_ms());
  }
}

// ---------------------------------------------------------------- life

// Moves the pet on, and says when it next needs that.
static double live(double due, double now) {
  static int last_anim;
  double x, y;
  if (pet.chasing && hypr_pointer(&x, &y)) follow(x, y);
  double wait = pet_tick(&pet, now);
  if (pet.mode == REST && pet.anim != last_anim) {  // done with those drawings
    last_anim = pet.anim;
    sheet_tidy(&sheet);
  }
  screen_show(&pet, &sheet, opacity);
  // Keep to the beat, rather than drifting by the time each tick takes.
  return fmin(fmax(due + wait, now + 1), now + wait);
}

static void loop(int events) {
  static Lines from_shell, from_hyprland;
  sigset_t none;  // are blocked while it waits, only in between
  sigemptyset(&none);
  double due = now_ms();
  while (running) {
    bool told = tell_hyprland();
    int desktop = screen_prepare();
    if (desktop < 0) return;
    struct pollfd fds[] = { { desktop, POLLIN, 0 }, { events, POLLIN, 0 }, { STDIN_FILENO, POLLIN, 0 } };
    double left = visible() ? fmax(0, due - now_ms()) : INFINITY;
    if (!told) left = fmin(left, 500);
    struct timespec wait = { 0 };
    if (isfinite(left)) wait = (struct timespec){ (time_t)(left / 1000), (long)(fmod(left, 1000) * 1e6) };
    if (ppoll(fds, 3, isfinite(left) ? &wait : NULL, &none) < 0) fds[0].revents = fds[1].revents = fds[2].revents = 0;

    bool was_busy = pet.chasing && visible();
    if (!screen_read(fds[0].revents)) return;
    if (fds[1].revents && !lines_read(&from_hyprland, events, event)) return;
    if (fds[2].revents && !lines_read(&from_shell, STDIN_FILENO, command)) return;
    if (!visible()) {
      screen_hide();
      continue;
    }
    double now = now_ms();
    if (pet.chasing && !was_busy) due = now;  // there is news
    if (now >= due) due = live(due, now);
    else if (screen_unfinished()) screen_show(&pet, &sheet, opacity);
  }
}

// When its plugin goes, the shell kills what it started without a warning. So that is
// only a doorman: the pet is its child, hears of its end, and has the time to put
// everything back. Should the pet itself fall over, the doorman does it instead.
// Returns in the pet alone, with the signals blocked that loop() listens for.
static void post_doorman(void) {
  signal(SIGCHLD, SIG_DFL);  // ignored, as it may be from the start, there would be no news of the child
  sigset_t news;
  sigemptyset(&news);
  sigaddset(&news, SIGTERM);
  sigaddset(&news, SIGINT);
  sigaddset(&news, SIGCHLD);
  sigprocmask(SIG_BLOCK, &news, NULL);

  pid_t doorman = getpid(), child = fork();
  if (child < 0) exit(1);
  if (child == 0) {
    prctl(PR_SET_PDEATHSIG, SIGTERM);
    if (getppid() != doorman) exit(0);  // gone already
    return;
  }
  int signal, status = 0;
  do {
    sigwait(&news, &signal);
    if (signal != SIGCHLD) kill(child, SIGTERM);
  } while (waitpid(child, &status, WNOHANG) != child);
  if (WIFEXITED(status)) exit(WEXITSTATUS(status));
  put_back(child);
  exit(1);
}

int main(int argc, char **argv) {
  char file[PATH_MAX];
  closefrom(3);                      // build.sh has the program itself open
  prctl(PR_SET_NAME, "cutecursor");  // what hypr.lua and pointer.sh look for to know we are still there
  if (argc != 2) {
    fprintf(stderr, "usage: cutecursor <plugin folder>\n");
    return 2;
  }
  folder = argv[1];
  int length = snprintf(file, sizeof file, "%s/native/hypr.lua", folder);
  if (length < 0 || (size_t)length >= sizeof file || !hypr_quote(hooks, sizeof hooks, file)) {
    fprintf(stderr, "the path of the plugin is too long\n");
    return 2;
  }
  load_pointer_script();
  post_doorman();

  struct sigaction stop = { .sa_handler = quit };
  sigaction(SIGTERM, &stop, NULL);
  sigaction(SIGINT, &stop, NULL);
  signal(SIGCHLD, SIG_IGN);
  signal(SIGPIPE, SIG_IGN);
  srand((unsigned)time(NULL) ^ (unsigned)getpid());

  if (!screen_open()) return 1;
  int events = hypr_events();
  if (events < 0) {
    fprintf(stderr, "Hyprland is not running\n");
    return 1;
  }

  double x = 0, y = 0;
  hypr_pointer(&x, &y);
  pet = (Pet){ .random = chance, .size = 72, .frame_ms = 1000.0 / 60 };
  pet_place(&pet, x, y, now_ms());
  follow(x, y);

  loop(events);

  screen_close();
  put_back(getpid());
  return 0;
}
