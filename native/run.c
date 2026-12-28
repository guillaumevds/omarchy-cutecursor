#include "run.h"
#include <fcntl.h>
#include <signal.h>
#include <spawn.h>
#include <stdio.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

extern char **environ;

// main.c ignores SIGCHLD, so what has ended leaves nothing behind to clean up.

pid_t run(const char *const arguments[]) {
  pid_t program = 0;
  posix_spawn_file_actions_t files;
  posix_spawnattr_t attributes;
  sigset_t none, all;
  sigemptyset(&none);
  sigfillset(&all);
  posix_spawn_file_actions_init(&files);
  posix_spawnattr_init(&attributes);

  // It gets no share in what is ours: not what the shell tells us, nor how we treat signals.
  posix_spawn_file_actions_addopen(&files, STDIN_FILENO, "/dev/null", O_RDONLY, 0);
  posix_spawnattr_setsigmask(&attributes, &none);
  posix_spawnattr_setsigdefault(&attributes, &all);
  posix_spawnattr_setflags(&attributes, POSIX_SPAWN_SETSIGMASK | POSIX_SPAWN_SETSIGDEF);

  int error = posix_spawnp(&program, arguments[0], &files, &attributes, (char *const *)arguments, environ);
  if (error) fprintf(stderr, "could not start %s: %s\n", arguments[0], strerror(error));
  posix_spawnattr_destroy(&attributes);
  posix_spawn_file_actions_destroy(&files);
  return error ? 0 : program;
}

bool run_going(pid_t program) { return program > 0 && waitpid(program, NULL, WNOHANG) == 0; }

void run_wait(pid_t program) { if (program > 0) waitpid(program, NULL, 0); }
