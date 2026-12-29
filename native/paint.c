#include "paint.h"
#include "frames.h"
#include <fcntl.h>
#include <math.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <unistd.h>

bool sheet_open(Sheet *sheet, const char *file, int cell) {
  if (cell < 16 || cell > 1024) return false;
  size_t bytes = (size_t)cell * (size_t)cell * CELLS * sizeof *sheet->pixels;
  int fd = open(file, O_RDONLY | O_CLOEXEC | O_NOFOLLOW | O_NONBLOCK);
  if (fd < 0) return false;
  struct stat info;
  bool fits = fstat(fd, &info) == 0 && S_ISREG(info.st_mode) && info.st_uid == getuid() && (size_t)info.st_size == bytes;
  // Mapped rather than read: only the drawings in use take up any memory.
  void *pixels = fits ? mmap(NULL, bytes, PROT_READ, MAP_PRIVATE, fd, 0) : MAP_FAILED;
  close(fd);
  if (pixels == MAP_FAILED) return false;
  if (sheet->pixels) munmap((void *)sheet->pixels, sheet->bytes);
  *sheet = (Sheet){ pixels, bytes, cell };
  return true;
}

// The page cache still has them, should they be wanted again.
void sheet_tidy(const Sheet *sheet) { madvise((void *)sheet->pixels, sheet->bytes, MADV_DONTNEED); }

// From a (at t 0) to b (at t 256), each of the four channels.
static uint32_t blend(uint32_t a, uint32_t b, unsigned t) {
  uint32_t low = ((a & 0xff00ff) * (256 - t) + (b & 0xff00ff) * t) >> 8 & 0xff00ff;
  uint32_t high = ((a >> 8 & 0xff00ff) * (256 - t) + (b >> 8 & 0xff00ff) * t) & 0xff00ff00;
  return low | high;
}

static void paint_upright(uint32_t *to, int side, const uint32_t *from, int cell, bool flip) {
  int margin = (side - cell) / 2;
  for (int y = 0; y < cell; y++) {
    uint32_t *row = to + (y + margin) * side + margin;
    const uint32_t *line = from + y * cell;
    if (!flip) memcpy(row, line, (size_t)cell * sizeof *row);
    else for (int x = 0; x < cell; x++) row[x] = line[cell - 1 - x];
  }
}

// Goes over the buffer, and looks up where in the drawing each pixel comes from,
// in steps of 1/65536 pixel. Four neighbors make a smooth one.
static void paint_leaning(uint32_t *to, int side, const uint32_t *from, int cell, bool flip, double lean) {
  static const double ONE = 65536, DEGREES = 57.29577951;
  double angle = lean / DEGREES, middle = side / 2.0 - 0.5, half = cell / 2.0 - 0.5;
  int64_t cosine = lround(cos(angle) * ONE), sine = lround(sin(angle) * ONE), mirror = flip ? -1 : 1;
  for (int y = 0; y < side; y++) {
    int64_t dx = (int64_t)(-middle * ONE), dy = (int64_t)((y - middle) * ONE);
    int64_t from_x = (int64_t)(half * ONE) + mirror * ((dx * cosine + dy * sine) >> 16);
    int64_t from_y = (int64_t)(half * ONE) + ((-dx * sine + dy * cosine) >> 16);
    for (int x = 0; x < side; x++, from_x += mirror * cosine, from_y -= sine) {
      int64_t ix = from_x >> 16, iy = from_y >> 16;
      if (ix < 0 || iy < 0 || ix >= cell - 1 || iy >= cell - 1) continue;
      const uint32_t *p = from + iy * cell + ix;
      unsigned tx = from_x >> 8 & 255, ty = from_y >> 8 & 255;
      to[y * side + x] = blend(blend(p[0], p[1], tx), blend(p[cell], p[cell + 1], tx), ty);
    }
  }
}

void paint(uint32_t *to, int side, const Sheet *sheet, int frame, bool flip, double lean, unsigned opacity) {
  int cell = sheet->cell;
  const uint32_t *from = sheet->pixels + (size_t)frame * (size_t)cell * (size_t)cell;
  size_t pixels = (size_t)side * (size_t)side;
  memset(to, 0, pixels * sizeof *to);
  if (lean == 0) paint_upright(to, side, from, cell, flip);
  else paint_leaning(to, side, from, cell, flip, lean);
  if (opacity >= 256) return;
  for (size_t i = 0; i < pixels; i++) if (to[i]) to[i] = blend(0, to[i], opacity);
}
