// The pet's voice: the recordings in sounds/<animal>/, played by PipeWire's pw-play.
#pragma once
#include <stdbool.h>

void voice_of(const char *folder, const char *animal);  // folder is the plugin's
void voice_volume(double volume);                        // 0 for none, up to 1
void voice_speak(bool tired, double now);
