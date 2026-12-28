#include "lines.h"
#include <errno.h>
#include <string.h>
#include <unistd.h>

bool lines_read(Lines *in, int from, void (*handle)(char *line)) {
  ssize_t n = read(from, in->text + in->used, sizeof in->text - in->used);
  if (n <= 0) return n < 0 && (errno == EINTR || errno == EAGAIN);
  in->used += (size_t)n;

  char *start = in->text, *end = in->text + in->used, *newline;
  while ((newline = memchr(start, '\n', (size_t)(end - start)))) {
    *newline = 0;
    if (!in->skipping) handle(start);
    in->skipping = false;
    start = newline + 1;
  }

  in->used = (size_t)(end - start);
  if (in->used == sizeof in->text) in->skipping = true;
  if (in->skipping) in->used = 0;
  else memmove(in->text, start, in->used);
  return true;
}
