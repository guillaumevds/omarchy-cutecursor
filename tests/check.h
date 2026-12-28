// CHECK(what should hold, "what was there instead", ...)
#pragma once
#include <stdio.h>

static int failures;
#define CHECK(ok, ...) do { \
  if (!(ok)) { \
    failures++; \
    printf("  FAILED %s:%d: %s  ", __FILE__, __LINE__, #ok); \
    printf(__VA_ARGS__); \
    puts(""); \
  } \
} while (0)
