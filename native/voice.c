#include "voice.h"
#include "run.h"
#include <limits.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static char sounds[PATH_MAX];  // the animal's folder
static int count;              // how many it has to choose from: 1.wav, 2.wav...
static double volume;

// Writes the path of one of its sounds. False if there is no such file.
static bool find_sound(char *file, size_t size, const char *name) {
  int length = snprintf(file, size, "%s/%s.wav", sounds, name);
  return length > 0 && (size_t)length < size && access(file, R_OK) == 0;
}

void voice_of(const char *folder, const char *animal) {
  char file[PATH_MAX], name[12];
  count = 0;
  if (strspn(animal, "abcdefghijklmnopqrstuvwxyz") != strlen(animal)) return;
  int length = snprintf(sounds, sizeof sounds, "%s/sounds/%s", folder, animal);
  if (length < 0 || (size_t)length >= sizeof sounds) return;
  do snprintf(name, sizeof name, "%d", count + 1);
  while (find_sound(file, sizeof file, name) && ++count < 99);
}

void voice_volume(double wanted) { volume = fmax(0, fmin(1, wanted)); }

void voice_speak(bool tired, double now) {
  static double last_time = -INFINITY;
  static int last_sound;
  static pid_t speaking;
  char file[PATH_MAX], loudness[16], name[12] = "tired";
  // One voice, not a choir.
  if (volume <= 0 || !count || now - last_time < 600 || run_going(speaking)) return;
  last_time = now;
  if (!tired) {  // any but the last one
    if (count > 1) last_sound = (last_sound + 1 + rand() % (count - 1)) % count;
    else last_sound = 0;
    snprintf(name, sizeof name, "%d", last_sound + 1);
  }
  if (!find_sound(file, sizeof file, name)) return;
  snprintf(loudness, sizeof loudness, "%.2f", volume);
  speaking = run((const char *const[]){ "timeout", "10", "pw-play", "--volume", loudness, file, NULL });
}
