#include "hyprland.h"
#include <ctype.h>
#include <fcntl.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/time.h>
#include <sys/un.h>
#include <unistd.h>

static int connect_to(const char *socket_name) {
  const char *runtime = getenv("XDG_RUNTIME_DIR"), *instance = getenv("HYPRLAND_INSTANCE_SIGNATURE");
  if (!runtime || !instance) return -1;
  struct sockaddr_un at = { .sun_family = AF_UNIX };
  int length = snprintf(at.sun_path, sizeof at.sun_path, "%s/hypr/%s/%s", runtime, instance, socket_name);
  if (length < 0 || (size_t)length >= sizeof at.sun_path) return -1;

  int fd = socket(AF_UNIX, SOCK_STREAM | SOCK_CLOEXEC, 0);
  if (fd < 0) return -1;
  struct timeval patience = { .tv_usec = 300000 };  // should Hyprland be stuck, don't get stuck with it
  setsockopt(fd, SOL_SOCKET, SO_RCVTIMEO, &patience, sizeof patience);
  setsockopt(fd, SOL_SOCKET, SO_SNDTIMEO, &patience, sizeof patience);
  if (connect(fd, (struct sockaddr *)&at, sizeof at) == 0) return fd;
  close(fd);
  return -1;
}

int hypr_events(void) {
  int fd = connect_to(".socket2.sock");
  if (fd >= 0) fcntl(fd, F_SETFL, O_NONBLOCK);
  return fd;
}

static bool request(const char *what, char *reply, size_t size) {
  int fd = connect_to(".socket.sock");
  if (fd < 0) return false;
  ssize_t length = (ssize_t)strlen(what), n = -1;
  if (write(fd, what, (size_t)length) == length) n = read(fd, reply, size - 1);
  close(fd);
  if (n <= 0) return false;
  reply[n] = 0;
  return true;
}

bool hypr_pointer(double *x, double *y) {
  char reply[64];
  return request("cursorpos", reply, sizeof reply) && sscanf(reply, "%lf, %lf", x, y) == 2;
}

bool hypr_lua(const char *format, ...) {
  char code[8192] = "eval ", reply[512];
  size_t start = strlen(code);
  va_list values;
  va_start(values, format);
  int length = vsnprintf(code + start, sizeof code - start, format, values);
  va_end(values);
  if (length < 0 || (size_t)length >= sizeof code - start) {
    fprintf(stderr, "too much Lua to send\n");
    return true;  // trying again won't help
  }
  if (!request(code, reply, sizeof reply)) return false;
  if (strncmp(reply, "ok", 2) != 0) fprintf(stderr, "Hyprland: %s\n", reply);
  return true;
}

bool hypr_quote(char *to, size_t size, const char *text) {
  size_t used = 0;
  if (size < 3) return false;
  to[used++] = '"';
  for (; *text; text++) {
    unsigned char c = (unsigned char)*text;
    if (used + 6 > size) return false;  // room for \123, the last quote and the 0
    if (isalnum(c) || strchr("/._- ", c)) to[used++] = *text;
    else used += (size_t)sprintf(to + used, "\\%03u", c);
  }
  to[used++] = '"';
  to[used] = 0;
  return true;
}
