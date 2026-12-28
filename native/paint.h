// The sheet of drawings, and how one of them is painted.
#pragma once
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

// Every drawing of one animal: CELLS squares, one after the other, their pixels
// premultiplied ARGB. dye.sh makes the file.
typedef struct {
  const uint32_t *pixels;  // NULL without a sheet
  size_t bytes;
  int cell;                // the width and height of a drawing, in pixels
} Sheet;

bool sheet_open(Sheet *sheet, const char *file, int cell);  // instead of what it held; false if unfit
void sheet_tidy(const Sheet *sheet);                        // lets go of the memory it takes

// Paints one drawing in the middle of a square buffer, `side` pixels wide, which
// is at least as wide as the drawing. opacity goes from 0 to 256.
void paint(uint32_t *to, int side, const Sheet *sheet, int frame, bool flip, double lean, unsigned opacity);
