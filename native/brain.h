// The pet's mind: where it is, what it is doing, and when it next needs attention.
// It knows nothing of Wayland or Hyprland, so tests/brain.c can run it through
// simulated time. All times are in milliseconds, all places in desktop pixels.
#pragma once
#include <stdbool.h>

typedef struct { double x, y; } Spot;

typedef struct {
  // Set by the caller.
  double size;                // of the animal, in pixels
  double frame_ms;            // between ticks while on the move
  bool attached;              // it is the pointer, rather than chasing it
  double bx, by, bw, bh;      // the monitor the pointer is on; bw is 0 if unknown
  double (*random)(void);     // 0 up to, but not including, 1

  // Read by the caller.
  double x, y;                // the spot under its feet
  double dx, lift, lean;      // how far it is off that spot, and its tilt in degrees
  bool flip;                  // it faces left
  int frame, anim;            // the cell of the sheet to show, and the animation it is from
  bool chasing;               // wants to be told where the pointer is before each tick
  bool tired;
  enum { REST, MOVE, CROUCH, JUMP, LAND } mode;

  // Its own business.
  double px, py;              // the pointer
  double last;                // the time of the last tick
  double still_since;         // when the pointer last moved
  double speed, energy;       // pixels a second; 1 is fresh, 0 is worn out
  int side;                   // of the pointer it sits on: -1 left, 1 right

  double anim_at;             // when the animation began
  int loops;                  // how often to play it, 0 for as long as it lasts
  bool hold;                  // it is over, but its last frame stays

  double rest_since, next_beat;     // boredom, and when it next does something about it
  bool asleep;
  double slept_at;
  int trick;                  // the antic it is performing, or NONE
  bool facing;                // the way it faced as that began
  unsigned long long done;    // antics played since each was last due, a bit each

  bool has_goal;              // it is after a click, made at goal_at
  double gx, gy, goal_at;
  double crouch_until, settle_at;
  double jx0, jy0, jx1, jy1, jump_at, jump_ms, jump_h;
} Pet;

void pet_place(Pet *p, double x, double y, double now);    // begin, beside the pointer
void pet_return(Pet *p, double now);                       // to its side, after a while out of sight
void pet_pointer(Pet *p, double x, double y, double now);  // the pointer is here
void pet_click(Pet *p, double x, double y, double now);    // something was clicked

// Moves the pet on. Returns the milliseconds until the next tick, however far off.
double pet_tick(Pet *p, double now);
