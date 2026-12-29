// The little window the pet lives in, and the monitors it can be on. It is a Wayland
// layer surface just big enough for one drawing, that moves about by its margins.
#pragma once
#include "brain.h"
#include "paint.h"

typedef struct { int x, y, w, h, hz; } Area;  // of a monitor, on the desktop

bool screen_open(void);   // false, with a word on stderr, if this desktop won't do
void screen_close(void);

// Around waiting for something to happen: prepare, poll the file descriptor, and
// say whether it has something to read. -1 and false once the desktop is gone.
int screen_prepare(void);
bool screen_read(bool arrived);

bool screen_monitor_at(double x, double y, Area *area);

// How big the pet is, and the drawings it is shown with. False without memory for it.
bool screen_resize(int size, int cell);

// Puts the pet on screen as it now is. Sends nothing if nothing changed.
void screen_show(const Pet *pet, const Sheet *sheet, unsigned opacity);
bool screen_unfinished(void);  // the window has become ready since: show it again
void screen_hide(void);
