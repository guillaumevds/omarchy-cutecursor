// The small parts of the native program, one by one: reading lines, painting, quoting,
// and running other programs. Built with sanitizers, which see every step out of line.
#include "../native/frames.h"
#include "../native/hyprland.h"
#include "../native/lines.h"
#include "../native/paint.h"
#include "../native/run.h"
#include "check.h"
#include <signal.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/un.h>
#include <unistd.h>

// ---------------------------------------------------------------- lines

static char heard[1 << 16];
static size_t heard_length;
static void hear(char *line) {
  size_t length = strlen(line);
  if (heard_length + length + 2 > sizeof heard) return;
  memcpy(heard + heard_length, line, length);
  heard_length += length;
  heard[heard_length++] = '\n';
  heard[heard_length] = 0;
}

// Sends text in pieces of all sizes, and returns what was made of it.
static const char *say(const char *text, size_t length) {
  static Lines in;
  int ends[2];
  heard_length = 0;
  heard[0] = 0;
  in = (Lines){ 0 };
  if (pipe(ends) != 0) return "no pipe";
  while (length) {
    size_t piece = 1 + (size_t)rand() % 5000;
    if (piece > length) piece = length;
    if (write(ends[1], text, piece) != (ssize_t)piece) return "not sent";
    text += piece; length -= piece;
    CHECK(lines_read(&in, ends[0], hear), "stopped early");
    while (piece > sizeof in.text - 1 && piece > 4096) { lines_read(&in, ends[0], hear); piece -= 4096; }
  }
  close(ends[1]);
  while (lines_read(&in, ends[0], hear)) {}  // the rest, up to the end
  close(ends[0]);
  return heard;
}

static void reads_lines(void) {
  puts("cuts what it reads into lines");
  CHECK(!strcmp(say("one\ntwo\n\nthree\n", 15), "one\ntwo\n\nthree\n"), "%s", heard);
  CHECK(!strcmp(say("one\nunfinished", 14), "one\n"), "%s", heard);

  puts("leaves out a line that is too long, all of it");
  static char text[20000];
  for (int run = 0; run < 200; run++) {
    size_t length = 4096 + (size_t)rand() % 12000;
    memset(text, 'x', sizeof text);
    memcpy(text, "before\n", 7);
    for (size_t at = 4000; at + 40 < length; at += 1000) memcpy(text + 7 + at, "custom>>cutecursor click 1 1", 28);
    strcpy(text + 7 + length, "\nafter\n");
    CHECK(!strcmp(say(text, 7 + length + 7), "before\nafter\n"), "of %zu: %.60s", length, heard);
  }
  memset(text, 'x', sizeof text);
  text[4095] = '\n';  // the longest that fits
  CHECK(strlen(say(text, 4096)) == 4096, "%zu", strlen(heard));

  puts("isn't thrown by a zero in the middle");
  CHECK(!strcmp(say("a\0b\nnext\n", 9), "a\nnext\n"), "%s", heard);
}

// ---------------------------------------------------------------- painting

static void paints(void) {
  puts("paints upright, mirrored, leaning and see-through, within its buffer");
  for (int run = 0; run < 400; run++) {
    int cell = 16 + rand() % 90, side = cell + 2 * (rand() % 30), frame = rand() % 3;
    size_t drawing = (size_t)(cell * cell), buffer = (size_t)(side * side);
    // Exactly as big as needed, so that one step too far is noticed.
    uint32_t *pixels = malloc(3 * drawing * sizeof *pixels), *to = malloc(buffer * sizeof *to);
    for (size_t i = 0; i < 3 * drawing; i++) pixels[i] = 0xff000000u | (uint32_t)rand();
    Sheet sheet = { pixels, 3 * drawing * sizeof *pixels, cell };
    const uint32_t *from = pixels + (size_t)frame * drawing;
    int margin = (side - cell) / 2, x = rand() % cell, y = rand() % cell;
    const uint32_t *there = to + (y + margin) * side + margin;

    paint(to, side, &sheet, frame, false, 0, 256);
    CHECK(there[x] == from[y * cell + x], "%x", there[x]);
    paint(to, side, &sheet, frame, true, 0, 256);
    CHECK(there[x] == from[y * cell + cell - 1 - x], "%x", there[x]);
    paint(to, side, &sheet, frame, false, 0, 128);
    CHECK(there[x] >> 24 == 127, "%x", there[x]);

    unsigned opacity = 26 + (unsigned)rand() % 231;
    paint(to, side, &sheet, frame, rand() & 1, rand() % 57 - 28, opacity);
    for (size_t i = 0; i < buffer; i++) CHECK(to[i] >> 24 <= opacity, "%x", to[i]);
    if (margin) CHECK(to[0] == 0 || margin < cell / 4, "%x", to[0]);
    free(to);
    free(pixels);
  }
}

static void opens_sheets(void) {
  puts("takes only a sheet of the right size");
  char file[] = "/tmp/cutecursor-test-XXXXXX";
  int fd = mkstemp(file);
  Sheet sheet = { 0 };
  CHECK(fd >= 0 && ftruncate(fd, 16 * 16 * 4 * CELLS) == 0, "no file");
  CHECK(!sheet_open(&sheet, file, 17) && !sheet_open(&sheet, file, 0) && !sheet_open(&sheet, file, -16), "took it");
  CHECK(!sheet_open(&sheet, "/nowhere", 16) && !sheet.pixels, "took it");
  CHECK(sheet_open(&sheet, file, 16) && sheet.cell == 16 && sheet.pixels[16 * 16 * CELLS - 1] == 0, "refused it");
  sheet_tidy(&sheet);
  CHECK(sheet_open(&sheet, file, 16), "refused another");
  close(fd);
  char other[sizeof file + 4];
  snprintf(other, sizeof other, "%s.no", file);
  CHECK(symlink(file, other) == 0 && !sheet_open(&sheet, other, 16) && unlink(other) == 0, "followed a link");
  CHECK(mkfifo(other, 0600) == 0 && !sheet_open(&sheet, other, 16) && unlink(other) == 0, "took a pipe");
  unlink(file);
}

// ---------------------------------------------------------------- quoting

static void quotes(void) {
  puts("quotes any path for Lua");
  char quoted[64];
  CHECK(hypr_quote(quoted, sizeof quoted, "/a b/c-1_x.lua") && !strcmp(quoted, "\"/a b/c-1_x.lua\""), "%s", quoted);
  CHECK(hypr_quote(quoted, sizeof quoted, "\"]]\\\n\xc3\xa9") && !strcmp(quoted, "\"\\034\\093\\093\\092\\010\\195\\169\""), "%s", quoted);
  char longer[128] = "";
  memset(longer, '"', sizeof longer - 1);
  CHECK(!hypr_quote(quoted, sizeof quoted, longer), "%s", quoted);
}

// ---------------------------------------------------------------- asking Hyprland

// Answers one request, as Hyprland would, provided it is the one expected.
static pid_t answer(int listening, const char *expected, const char *reply) {
  pid_t child = fork();
  if (child) return child;
  char got[200] = "";
  int fd = accept(listening, NULL, NULL);
  if (read(fd, got, sizeof got - 1) > 0 && !strcmp(got, expected)) _exit(write(fd, reply, strlen(reply)) < 0);
  _exit(1);
}

static void asks_hyprland(void) {
  puts("knows whether Hyprland got the message");
  char folder[] = "/tmp/cutecursor-test-XXXXXX", place[80];
  struct sockaddr_un at = { .sun_family = AF_UNIX };
  if (!mkdtemp(folder)) return (void)(failures++);
  setenv("XDG_RUNTIME_DIR", folder, 1);
  setenv("HYPRLAND_INSTANCE_SIGNATURE", "test", 1);
  double x = 1, y = 2;
  CHECK(!hypr_lua("nobody there") && !hypr_pointer(&x, &y) && hypr_events() == -1, "somebody is there");

  snprintf(place, sizeof place, "%s/hypr", folder);
  mkdir(place, 0700);
  snprintf(place, sizeof place, "%s/hypr/test", folder);
  mkdir(place, 0700);
  snprintf(at.sun_path, sizeof at.sun_path, "%s/.socket.sock", place);
  int listening = socket(AF_UNIX, SOCK_STREAM | SOCK_CLOEXEC, 0);
  CHECK(bind(listening, (struct sockaddr *)&at, sizeof at) == 0 && listen(listening, 1) == 0, "no socket");
  pid_t child = answer(listening, "eval rest(1, 2)", "ok");
  CHECK(hypr_lua("rest(%d, %d)", 1, 2), "no answer");
  run_wait(child);
  child = answer(listening, "cursorpos", "640, -36");
  CHECK(hypr_pointer(&x, &y) && x == 640 && y == -36, "%f, %f", x, y);
  run_wait(child);
  child = answer(listening, "eval nothing", "");
  CHECK(!hypr_lua("nothing"), "no answer is not an answer");
  run_wait(child);
  CHECK(!hypr_lua("stuck"), "an answer, from nobody");  // it connects, but nobody reads

  close(listening);
  unlink(at.sun_path);
  rmdir(place);
  snprintf(place, sizeof place, "%s/hypr", folder);
  rmdir(place);
  rmdir(folder);
}

// ---------------------------------------------------------------- running

static void runs(void) {
  puts("runs a program without sharing our input or how we treat signals");
  sigset_t term;
  sigemptyset(&term);
  sigaddset(&term, SIGTERM);
  sigprocmask(SIG_BLOCK, &term, NULL);
  signal(SIGCHLD, SIG_IGN);
  signal(SIGPIPE, SIG_IGN);
  char file[] = "/tmp/cutecursor-test-XXXXXX", got[200] = "";
  int fd = mkstemp(file);
  pid_t program = run((const char *const[]){ "sh", "-c", "{ readlink /proc/self/fd/0; grep -E 'SigBlk|SigIgn' /proc/self/status; } > \"$0\"", file, NULL });
  run_wait(program);
  CHECK(program > 0 && !run_going(program), "still going");
  CHECK(read(fd, got, sizeof got - 1) > 0, "nothing");
  CHECK(!strcmp(got, "/dev/null\nSigBlk:\t0000000000000000\nSigIgn:\t0000000000000000\n"), "%s", got);
  close(fd);
  unlink(file);

  program = run((const char *const[]){ "sleep", "5", NULL });
  CHECK(run_going(program), "gone already");
  kill(program, SIGTERM);
  run_wait(program);
  CHECK(!run_going(program) && !run_going(0), "still going");
}

int main(void) {
  srand(7);
  reads_lines();
  paints();
  opens_sheets();
  quotes();
  asks_hyprland();
  runs();
  return failures != 0;
}
