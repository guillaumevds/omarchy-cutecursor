// Talks to Hyprland over its two sockets: one takes requests, the other tells of events.
#pragma once
#include <stdbool.h>
#include <stddef.h>

int hypr_events(void);  // to poll and read lines from; -1 if Hyprland isn't there
bool hypr_pointer(double *x, double *y);

// Runs a line of Lua inside Hyprland. What it complains about goes to stderr. False if
// there is no answer: when Hyprland is stuck for a moment, what we ask may get lost.
__attribute__((format(printf, 1, 2))) bool hypr_lua(const char *format, ...);

// Writes text as a Lua string, quotes and all. False if it doesn't fit.
bool hypr_quote(char *to, size_t size, const char *text);
