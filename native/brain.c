#include "brain.h"
#include "frames.h"
#include <math.h>
#include <stddef.h>

static const double TAU = 6.283185307;
static const double DEGREES = 57.29577951;  // in a radian

static const double RUN = 420;        // pixels a second from which a walk becomes a run
static const double STAMINA = 9;      // seconds of running until worn out
static const double RECOVERY = 8;     // seconds of rest until fresh again
static const double ARRIVED = 3;      // pixels from where it wants to be that will do

static const double RESTLESS = 5000;  // ms without anything to do until it gets silly
static const double DROWSY = 150000;  // and until it falls asleep
static const double NAP = 240000;     // ms asleep until it feels like playing again

enum { NONE = -1 };

// Drawn from like cards: nothing comes back until everything of its kind has been
// seen. tools/antics.py is where they are made.
static const unsigned char ANTICS[] = { CALM, SILLY, ASLEEP };
enum {
  HABITS = sizeof (char[]){ CALM },
  AWAKE = HABITS + sizeof (char[]){ SILLY },
  ALL = sizeof ANTICS,
};
_Static_assert(ALL <= 64, "Pet.done has a bit for each");

static double clamp(double v, double lo, double hi) { return v < lo ? lo : v > hi ? hi : v; }

static double ease(double k) { return k <= 0 ? 0 : k >= 1 ? 1 : k * k * (3 - 2 * k); }

// ---------------------------------------------------------------- animation

static void play(Pet *p, int anim, double now, int times) {
  if (p->anim == anim && !times && !p->hold) return;  // already at it
  p->anim = anim;
  p->anim_at = now;
  p->loops = times;
  p->hold = false;
  p->frame = steps[anims[anim].at].cell;
}

// Moves the current animation on. Returns the ms until its next frame, or -1 once
// it has run its course.
static double animate(Pet *p, double now) {
  const Anim *a = &anims[p->anim];
  double t = fmax(0, now - p->anim_at);
  double total = p->loops ? (double)p->loops * a->ms : a->loop ? 0 : a->ms;
  if (total && t >= total) {
    p->frame = steps[a->at + a->n - 1].cell;
    return -1;
  }
  t = fmod(t, a->ms);
  int i = a->at;
  while (t >= steps[i].ms && i < a->at + a->n - 1) t -= steps[i++].ms;
  p->frame = steps[i].cell;
  return fmax(1, steps[i].ms - t);
}

// Some antics take the pet for a ride. Returns whether it is on the way.
static bool ride(Pet *p, double now) {
  const Anim *a = &anims[p->anim];
  double ms = now - p->anim_at - a->from;  // since it set off
  double t = ms / 1000, k = ms / (a->to - a->from), size = p->size;
  p->dx = p->lift = 0;
  p->flip = p->facing;
  if (a->path == STAY || k >= 1) return false;
  if (k < 0) return true;
  switch (a->path) {
  case SPIN:  // after its own tail
    p->flip = sin(t * 9) > 0;
    p->dx = cos(t * 9) * size * 0.2;
    p->lift = -sin(t * 9) * size * 0.07;
    break;
  case ZOOM:  // there and back, there and back
    p->dx = (p->facing ? -1 : 1) * sin(k * 2 * TAU) * size * 1.7;
    p->flip = p->facing != (cos(k * 2 * TAU) < 0);
    break;
  case RIDE: case BACK:  // out, turn round, and home; BACK does it in reverse
    p->dx = (p->facing == (a->path == RIDE) ? -1 : 1) * (1 - cos(k * TAU)) * size * 1.1;
    p->flip = p->facing != (k > 0.5);
    break;
  case FLOAT:
    p->lift = size * (0.3 + 0.03 * sin(t * 3)) * ease(fmin(k, 1 - k) * 5);
    break;
  case BALLOON: {  // up it goes, until the bang
    static const double BANG = 0.92;
    double fall = (k - BANG) / (1 - BANG);
    p->dx = sin(t * 2) * size * 0.12 * ease(k * 3);
    p->lift = size * 1.3 * (k < BANG ? ease(k / BANG) : 1 - fall * fall);
    break;
  }
  case SCARE:
    p->lift = 4 * k * (1 - k) * size * 1.1;
  }
  if (p->bw > 0) {  // not off the screen
    double half = size * 0.42;
    p->dx = clamp(p->x + p->dx, p->bx + half, p->bx + p->bw - half) - p->x;
    p->lift = fmin(p->lift, fmax(0, p->y - p->by - size * 0.92));
  }
  return true;
}

// ---------------------------------------------------------------- at rest

static void stop_trick(Pet *p) {
  p->trick = NONE;
  p->dx = p->lift = 0;
  p->next_beat = 0;
}

static void rest(Pet *p, double now) {
  p->mode = REST;
  p->lean = 0;
  p->speed = 0;
  p->rest_since = now;
  p->asleep = false;
  stop_trick(p);
  play(p, p->tired ? A_PANT : A_IDLE, now, p->tired ? 0 : 1);
}

static void tire(Pet *p, double seconds, bool running) {
  double change = running ? -seconds / STAMINA : seconds / (p->mode == REST ? RECOVERY : 25);
  p->energy = clamp(p->energy + change, 0, 1);
  if (p->energy < 0.3) p->tired = true;
  else if (p->energy > 0.6) p->tired = false;
}

// Deals an antic from those between first and last in ANTICS.
static int deal(Pet *p, int first, int last) {
  unsigned long long kind = (last < 64 ? 1ull << last : 0) - (1ull << first);
  if ((p->done & kind) == kind) p->done &= ~kind;
  int left = __builtin_popcountll(kind & ~p->done), nth = (int)(p->random() * left);
  for (int i = first; i < last; i++) {
    if (p->done >> i & 1 || nth-- > 0) continue;
    p->done |= 1ull << i;
    return ANTICS[i];
  }
  return ANTICS[first];
}

static void perform(Pet *p, int antic, double now) {
  int path = anims[antic].path;
  p->trick = antic;
  // Those that go somewhere go where there is room.
  if (path != STAY && p->bw > 0) p->flip = p->x > p->bx + p->bw / 2;
  if (path == BACK) p->flip = !p->flip;
  p->facing = p->flip;
  play(p, antic, now, 1);
}

// Time for something else: a blink, a habit, something silly, or a nap.
static void find_something_to_do(Pet *p, double now) {
  double bored = now - p->rest_since, chance = p->random();
  if (p->asleep && now - p->slept_at > NAP) {  // up again, for a round of play
    p->asleep = false;
    p->rest_since = now - DROWSY + 45000;
    perform(p, A_STRETCH, now);
  } else if (p->asleep) {
    if (chance < 0.2) perform(p, deal(p, AWAKE, ALL), now);
    else play(p, A_SLEEP, now, 2);
  } else if (bored > DROWSY) play(p, A_DOZE, now, 1);
  else if (bored > RESTLESS && chance < 0.6) perform(p, deal(p, HABITS, AWAKE), now);
  else if (bored > RESTLESS && chance < 0.8) perform(p, deal(p, 0, HABITS), now);
  else play(p, chance < 0.9 ? A_BLINK : A_IDLE, now, 1);
}

static double resting(Pet *p, double now) {
  if (p->tired) {
    play(p, A_PANT, now, 0);
    return animate(p, now);
  }
  if (p->anim == A_PANT) {  // got its breath back
    play(p, A_IDLE, now, 1);
    p->rest_since = now;
  }

  // It is either busy (next_beat is 0) or holding still until its next beat, which costs nothing.
  if (p->next_beat) {
    if (now < p->next_beat) return p->next_beat - now;
    p->next_beat = 0;
    p->hold = true;
    find_something_to_do(p, now);
    return animate(p, now);
  }

  double wait = animate(p, now);
  if (p->trick != NONE && p->trick != A_BAT && ride(p, now)) wait = wait > 0 ? fmin(wait, 33) : 33;
  if (wait > 0) return wait;

  p->trick = NONE;
  if (p->anim == A_DOZE) {
    p->asleep = true;
    p->slept_at = now;
    play(p, A_SLEEP, now, 4);
    return animate(p, now);
  }
  // Asleep: a few breaths now and then, and nothing in between.
  double pause = p->asleep ? 6000 : now - p->rest_since < 6000 ? 1200 : 700;
  p->next_beat = now + pause + p->random() * (p->asleep ? 5000 : 2200);
  p->hold = true;
  return p->next_beat - now;
}

// ---------------------------------------------------------------- pouncing

static void leap(Pet *p, double now, double x, double y) {
  double far = hypot(x - p->x, y - p->y);
  if (fabs(x - p->x) > 4) p->flip = x < p->x;
  p->mode = JUMP;
  p->lean = 0;
  p->has_goal = false;
  p->jx0 = p->x; p->jy0 = p->y;
  p->jx1 = x; p->jy1 = y;
  p->jump_at = now;
  p->jump_ms = 260 + fmin(260, far * 0.7);
  p->jump_h = p->size * 0.45 + fmin(far * 0.16, p->size);
}

// The three stages of a pounce. Each returns the ms until the next tick, or 0 once
// it is over.

static double crouching(Pet *p, double now) {
  if (now < p->crouch_until) {
    animate(p, now);
    return p->frame_ms;
  }
  if (p->has_goal) {
    leap(p, now, p->gx, p->gy);
    return p->frame_ms;
  }
  rest(p, now);
  return 0;
}

static double jumping(Pet *p, double now) {
  double k = (now - p->jump_at) / p->jump_ms;
  if (p->attached) {  // up and down, wherever the pointer goes
    p->jx0 = p->jx1 = p->px;
    p->jy0 = p->jy1 = p->py;
  }
  if (k < 1) {
    p->x = p->jx0 + (p->jx1 - p->jx0) * k;
    p->y = p->jy0 + (p->jy1 - p->jy0) * k;
    p->lift = 4 * k * (1 - k) * p->jump_h;
    p->anim = A_JUMP;
    p->frame = steps[anims[A_JUMP].at + (k < 0.3 ? 0 : k < 0.65 ? 1 : 2)].cell;
    return p->frame_ms;
  }
  p->x = p->jx1; p->y = p->jy1;
  p->lift = 0;
  p->mode = LAND;
  p->settle_at = now + 1100;  // stay on what was clicked, then step aside
  play(p, A_LAND, now, 1);
  return 0;
}

static double landing(Pet *p, double now) {
  double wait = animate(p, now);
  bool off_again = p->has_goal || (p->attached && now - p->still_since < 60);
  if (wait > 0 && !off_again) return p->attached ? p->frame_ms : wait;
  rest(p, now);
  if (!p->tired) play(p, A_MEOW, now, 1);
  return 0;
}

// ---------------------------------------------------------------- on the move

static void trot(Pet *p, double now, double seconds) {
  tire(p, seconds, p->speed > RUN);
  play(p, p->tired ? A_TIRED : p->speed > RUN ? A_RUN : A_WALK, now, 0);
  animate(p, now);
}

static void set_off(Pet *p) {
  if (p->mode == MOVE) return;
  stop_trick(p);
  p->mode = MOVE;
  p->asleep = false;
}

// Where to sit: beside the pointer, never on what it points at.
static Spot spot(Pet *p) {
  if (p->attached) return (Spot){ p->px, p->py };
  if (p->x < p->px - p->size * 0.2) p->side = -1;
  else if (p->x > p->px + p->size * 0.2) p->side = 1;
  double reach = p->size * 0.66;
  Spot s = { p->px + p->side * reach, p->py + p->size * 0.3 };
  if (p->bw > 0) {
    double half = p->size * 0.42, least = p->bx + half, most = p->bx + p->bw - half;
    double other = p->px - p->side * reach;
    if (s.x < least || s.x > most) s.x = other >= least && other <= most ? other : clamp(s.x, least, most);
    s.y = clamp(s.y, p->by + p->size * 0.92, p->by + p->bh - 2);
  }
  return s;
}

static void step_towards(Pet *p, double dx, double dy, double seconds) {
  double far = hypot(dx, dy), top = p->energy <= 0.02 ? 260 : p->tired ? 620 : 2600;
  p->speed += (clamp(far * 4.5, 130, top) - p->speed) * fmin(1, seconds * 9);
  double step = fmin(far, p->speed * seconds), vx = dx / far * p->speed, vy = dy / far * p->speed;
  p->x += dx / far * step;
  p->y += dy / far * step;
  if (fabs(vx) > 30 && fabs(dx) > 3) p->flip = vx < 0;
  double lean = clamp(atan2(vy, fabs(vx) + 1) * DEGREES, -28, 28) * (p->speed > RUN ? 1 : 0.5);
  p->lean += ((p->flip ? -lean : lean) - p->lean) * fmin(1, seconds * 12);
}

static double chase(Pet *p, double now, double elapsed) {
  double seconds = fmin(elapsed, 0.1);
  if (p->has_goal && now - p->goal_at > 2500) p->has_goal = false;  // too late

  Spot to = p->has_goal ? (Spot){ p->gx, p->gy } : spot(p);
  double dx = to.x - p->x, dy = to.y - p->y, far = hypot(dx, dy);

  if (p->has_goal && far < p->size * (p->tired ? 1.6 : 3.2)) {
    stop_trick(p);
    p->mode = CROUCH;
    p->lean = 0;
    if (fabs(dx) > 4) p->flip = dx < 0;
    p->crouch_until = now + (far < p->size * 0.4 ? 40 : 130);
    play(p, A_CROUCH, now, 0);
    return p->frame_ms;
  }

  // Small movements nearby are for watching, not for chasing.
  double near = hypot(p->px - p->x, p->py - (p->y - p->size * 0.35));
  bool wants_to_go = p->mode == MOVE || p->has_goal || near > p->size * 1.25
    || (now > p->settle_at && near < p->size * 0.38);
  if (wants_to_go && far > ARRIVED) {
    set_off(p);
    step_towards(p, dx, dy, seconds);
    trot(p, now, seconds);
    p->chasing = true;
    return p->frame_ms;
  }
  if (p->mode == MOVE) {
    rest(p, now);
    p->flip = p->px < p->x;
  }

  tire(p, elapsed, false);
  p->chasing = now - p->still_since < 250;
  // A pointer fidgeting within reach is worth a swipe, and wakes it up.
  bool ready = now - p->rest_since > 1500 && p->trick != A_BAT && !p->tired;
  if (p->chasing && (p->asleep || ready)) {
    stop_trick(p);
    p->asleep = false;
    p->rest_since = now;
    p->trick = A_BAT;
    p->flip = p->px < p->x;
    play(p, A_BAT, now, 2);
  }
  double wait = resting(p, now);
  if (now < p->settle_at) wait = fmin(wait, p->settle_at - now + 1);
  return p->chasing ? fmin(wait, 50) : wait;
}

static double be_the_pointer(Pet *p, double now, double elapsed) {
  double seconds = fmin(elapsed, 0.1);
  double dx = p->px - p->x, moved = hypot(dx, p->py - p->y);
  p->x = p->px; p->y = p->py;
  if (seconds > 0) p->speed += (moved / seconds - p->speed) * fmin(1, seconds * 14);
  if (fabs(dx) > 1) p->flip = dx < 0;
  p->chasing = now - p->still_since < 250;
  if (p->chasing && (p->mode == MOVE || moved > 0.5)) {
    set_off(p);
    trot(p, now, seconds);
    return p->frame_ms;
  }
  if (p->mode == MOVE) rest(p, now);
  tire(p, elapsed, false);
  double wait = resting(p, now);
  return p->chasing ? p->frame_ms : wait;
}

// ---------------------------------------------------------------- the outside

void pet_place(Pet *p, double x, double y, double now) {
  p->px = x; p->py = y;
  p->last = now;
  p->energy = 1;
  p->side = -1;
  p->done = 0;
  pet_return(p, now);
}

void pet_return(Pet *p, double now) {
  p->still_since = now;
  p->chasing = true;
  p->has_goal = false;
  Spot s = spot(p);
  p->x = s.x; p->y = s.y;
  rest(p, now);
  p->flip = p->px < p->x;
}

void pet_pointer(Pet *p, double x, double y, double now) {
  if (x == p->px && y == p->py) return;
  p->px = x; p->py = y;
  p->still_since = now;
  p->chasing = true;
}

void pet_click(Pet *p, double x, double y, double now) {
  p->px = x; p->py = y;
  p->still_since = now;
  p->chasing = true;
  if (p->attached) {
    if (p->mode == JUMP) return;
    stop_trick(p);
    leap(p, now, x, y);
    return;
  }
  p->has_goal = true;
  p->goal_at = now;
  p->gx = x;
  p->gy = y + p->size * 0.06;
  if (p->bw > 0) p->gy = clamp(p->gy, p->by + p->size * 0.92, p->by + p->bh);  // on the bar, hang from it
}

double pet_tick(Pet *p, double now) {
  double elapsed = clamp((now - p->last) / 1000, 0, 60), wait;
  p->last = now;
  if (p->mode == JUMP && (wait = jumping(p, now)) > 0) return wait;
  if (p->mode == LAND && (wait = landing(p, now)) > 0) return wait;
  if (p->mode == CROUCH && (wait = crouching(p, now)) > 0) return wait;
  return p->attached ? be_the_pointer(p, now, elapsed) : chase(p, now, elapsed);
}
