// Runs the pet through simulated time.
#include "../native/brain.h"
#include "../native/frames.h"
#include "check.h"
#include <math.h>
#include <stdlib.h>
#include <string.h>

static const unsigned char silly[] = { SILLY }, dreams[] = { ASLEEP };
static bool in(int anim, const unsigned char *list, size_t n) {
  while (n--) if (list[n] == anim) return true;
  return false;
}

static unsigned long seed;
static double chance(void) { seed = seed * 16807 % 2147483647; return (double)seed / 2147483647.0; }

static bool seen[ANIMS];  // during the last sim()
static int ticks;

static Pet fresh(unsigned long from) {
  Pet p = { .size = 72, .frame_ms = 16, .random = chance };
  seed = from;
  pet_place(&p, 500, 500, 0);
  return p;
}

// One tick, with everything about it checked.
static double tick(Pet *p, double now) {
  double wait = pet_tick(p, now);
  CHECK(wait > 0 && isfinite(wait), "waits %f in mode %d, anim %d", wait, (int)p->mode, p->anim);
  CHECK(isfinite(p->x + p->y + p->dx + p->lift + p->lean + p->speed), "is at %f,%f", p->x, p->y);
  CHECK(p->frame >= 0 && p->frame < CELLS && p->anim >= 0 && p->anim < ANIMS, "frame %d of anim %d", p->frame, p->anim);
  CHECK(fabs(p->lean) <= 28, "leans %f", p->lean);
  if (failures > 20) exit(1);
  return wait > 0 ? wait : 1;
}

typedef Spot (*Path)(double t);
static double sim(Pet *p, double from, double ms, Path pointer) {
  double t = from;
  memset(seen, 0, sizeof seen);
  for (ticks = 0; t < from + ms; ticks++) {
    if (pointer && p->chasing) {
      Spot at = pointer(t - from);
      pet_pointer(p, at.x, at.y, t);
    }
    t += tick(p, t);
    seen[p->anim] = true;
  }
  return t;
}

static Spot circle(double t) { return (Spot){ 960 + 800 * cos(t / 250), 540 + 400 * sin(t / 250) }; }
static Spot right(double t) { return (Spot){ 500 + t, 500 }; }

static void chases(void) {
  puts("runs to a far pointer and stops beside it");
  Pet p = fresh(7);
  pet_pointer(&p, 1500, 300, 0);
  sim(&p, 0, 3000, NULL);
  CHECK(seen[A_RUN] && seen[A_WALK], "it didn't");
  CHECK(p.mode == REST && fabs(p.x - 1500) > 30 && fabs(p.x - 1500) < 60, "x %f", p.x);
}

static void pounces(void) {
  puts("pounces onto the clicked spot, near or far");
  const Spot spots[] = { { 700, 420 }, { 1700, 900 }, { 505, 498 } };
  for (int i = 0; i < 3; i++) {
    Pet p = fresh(7);
    pet_click(&p, spots[i].x, spots[i].y, 10);
    bool landed = false;
    for (double t = 10; t < 3000 && !landed;) {
      t += tick(&p, t);
      landed = p.mode == LAND && hypot(p.x - spots[i].x, p.y - spots[i].y) < 8;
    }
    CHECK(landed, "spot %d", i);
  }
}

static void tires(void) {
  puts("tires after a long run, then recovers");
  Pet p = fresh(7);
  double t = sim(&p, 0, 14000, circle);
  CHECK(seen[A_TIRED] && p.tired, "energy %f", p.energy);
  sim(&p, t, 14000, NULL);
  CHECK(seen[A_PANT] && !p.tired, "energy %f", p.energy);
}

static void sleeps(void) {
  puts("gets bored, then sleeps with hardly any wakeups");
  Pet p = fresh(7);
  double t = sim(&p, 0, 190000, NULL);
  CHECK(seen[A_BLINK] && seen[A_DOZE] && seen[A_SLEEP], "it didn't");
  t = sim(&p, t, 60000, NULL);
  for (int i = 0; i < ANIMS; i++) CHECK(!seen[i] || i == A_SLEEP || in(i, dreams, sizeof dreams), "anim %d", i);
  CHECK(ticks / 60.0 < 2.5 && !p.chasing, "%f a second", ticks / 60.0);

  puts("wakes when the pointer moves nearby");
  pet_pointer(&p, p.px + 5, p.py, t);
  tick(&p, t);
  CHECK(p.anim == A_BAT, "anim %d", p.anim);

  puts("wakes from its nap for another round");
  p = fresh(7);
  t = sim(&p, 0, 190000, NULL);
  sim(&p, t, 260000, NULL);
  bool played = false;
  for (size_t i = 0; i < sizeof silly; i++) played |= seen[silly[i]];
  CHECK(played && seen[A_DOZE], "it didn't");
}

static void entertains(void) {
  puts("shows everything it can do before repeating itself, and stays on the screen");
  Pet p = fresh(11);
  p.bw = 1920; p.bh = 1080;
  int times[ANIMS] = { 0 }, count = 0;
  double t = 0;
  while (count < (int)sizeof silly) {
    int before = p.trick;
    t += tick(&p, t);
    p.rest_since = t - 20000;  // never sleepy
    CHECK(p.x + p.dx > 29 && p.y - p.lift > 60, "anim %d at %f,%f", p.anim, p.x + p.dx, p.y - p.lift);
    if (p.trick == before || p.trick < 0 || !in(p.trick, silly, sizeof silly)) continue;
    count++;
    CHECK(++times[p.trick] == 1, "anim %d again after %d", p.trick, count);
  }
  CHECK(t / count < 15000, "one every %f s", t / count / 1000);

  puts("has its timing right");
  for (int i = 0; i < ANIMS; i++) {
    const Anim *a = &anims[i];
    int sum = 0;
    for (int k = 0; k < a->n; k++) sum += steps[a->at + k].ms;
    CHECK(sum == a->ms, "anim %d lasts %d, not %d", i, sum, a->ms);
    CHECK(a->path == STAY || (a->from >= 0 && a->from < a->to && a->to <= a->ms), "anim %d", i);
  }
}

static void returns(void) {
  puts("comes back beside the pointer after a while out of sight");
  Pet p = fresh(7);
  pet_pointer(&p, 1500, 900, 90000);
  pet_return(&p, 90000);
  CHECK(p.mode == REST && fabs(p.x - 1500) < 60 && fabs(p.y - 900) < 60, "%f,%f", p.x, p.y);
}

static void is_the_pointer(void) {
  puts("as the pointer, stays on it and hops on a click");
  Pet p = fresh(7);
  p.attached = true;
  double t = sim(&p, 0, 1000, right);
  CHECK(fabs(p.x - p.px) < 1, "x %f", p.x);
  pet_click(&p, p.px, p.py, t);
  tick(&p, t);
  tick(&p, t + 130);
  CHECK(p.anim == A_JUMP && p.lift > 20 && p.x == p.px, "anim %d lift %f", p.anim, p.lift);
}

static void minds_the_edges(void) {
  puts("stays on the monitor in a corner, and hangs from the bar");
  Pet p = fresh(7);
  p.bw = 1920; p.bh = 1080;
  pet_pointer(&p, 1918, 2, 0);
  sim(&p, 0, 3000, NULL);
  CHECK(p.x + 30 < 1920 && p.y > 60, "%f,%f", p.x, p.y);
  pet_click(&p, 900, 10, 3000);
  for (double t = 3000; t < 5000 && p.mode != LAND;) t += tick(&p, t);
  CHECK(p.mode == LAND && fabs(p.x - 900) < 8 && p.y > 60, "%f,%f", p.x, p.y);
}

// Anything can happen: clicks, leaps of the pointer, monitors that change under it,
// so that it isn't even on one. Left alone, the pet must always come to rest.
static void survives(void) {
  puts("survives whatever happens, and always settles");
  static const double sizes[] = { 48, 72, 104 };
  for (unsigned run = 0; run < 10000; run++) {
    Pet p = fresh(run * 7919 + 1);
    p.size = sizes[run % 3];
    p.attached = run % 4 == 0;
    double t = 0, x = 0, y = 0;
    for (int i = 0; i < 300; i++) {
      double k = chance();
      if (k < 0.08) { x = chance() * 4000 - 500; y = chance() * 3000 - 500; }
      if (k < 0.08) pet_pointer(&p, x, y, t);
      else if (k < 0.11) pet_click(&p, x, y, t);
      else if (k < 0.12) pet_return(&p, t);
      else if (k < 0.13) p.attached = !p.attached;
      else if (k < 0.15) {
        p.bx = chance() * 2000 - 1000; p.by = chance() * 2000 - 1000;
        p.bw = chance() < 0.2 ? 0 : 100 + chance() * 3000; p.bh = 100 + chance() * 2000;
      }
      t += tick(&p, t);
    }
    t = sim(&p, t, 30000, NULL);
    double x_then = p.x, y_then = p.y;
    sim(&p, t, 20000, NULL);
    CHECK(p.mode == REST && !p.chasing && p.x == x_then && p.y == y_then, "run %u: mode %d", run, (int)p.mode);
    CHECK(ticks < 20 * 35, "run %u: %d ticks a second", run, ticks / 20);
  }
}

int main(void) {
  chases();
  pounces();
  tires();
  sleeps();
  entertains();
  returns();
  is_the_pointer();
  minds_the_edges();
  survives();
  return failures != 0;
}
