// Runs other programs: pw-play for the voice, and pointer.sh for the laser dot.
#pragma once
#include <stdbool.h>
#include <sys/types.h>

// Starts a program, given as its arguments with a NULL at the end. 0 if that failed.
pid_t run(const char *const arguments[]);
bool run_going(pid_t program);  // is it still at it?
void run_wait(pid_t program);   // until it is done
