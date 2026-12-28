// Cuts what arrives over a socket or a pipe into lines.
#pragma once
#include <stdbool.h>
#include <stddef.h>

typedef struct {
  char text[4096];
  size_t used;
  bool skipping;  // the rest of a line that was too long to keep
} Lines;

// Reads what there is, and hands on each line that is complete, without its newline.
// A line that doesn't fit is left out altogether. False once the other end has closed.
bool lines_read(Lines *in, int from, void (*handle)(char *line));
