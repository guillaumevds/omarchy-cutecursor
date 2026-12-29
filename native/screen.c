#include "screen.h"
#include "viewporter.h"
#include "wlr-layer-shell-unstable-v1.h"
#include "xdg-output-unstable-v1.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <unistd.h>
#include <wayland-client.h>

// layer-shell's generated code refers to xdg-shell's popups, which we never use.
const struct wl_interface xdg_popup_interface = { "xdg_popup", 1, 0, NULL, 0, NULL };

typedef struct Monitor {
  struct wl_output *output;
  struct zxdg_output_v1 *details;
  uint32_t id;
  Area area;
  struct Monitor *next;
} Monitor;

typedef struct {
  struct wl_buffer *wl;
  uint32_t *pixels;
  bool busy;  // Hyprland is still reading it
} Buffer;

static struct wl_display *display;
static struct wl_compositor *compositor;
static struct wl_shm *shm;
static struct zwlr_layer_shell_v1 *layer_shell;
static struct wp_viewporter *viewporter;
static struct zxdg_output_manager_v1 *output_manager;
static Monitor *monitors;

static struct wl_surface *surface;  // the window, NULL while hidden
static struct zwlr_layer_surface_v1 *layer;
static struct wp_viewport *viewport;
static Monitor *home;               // the monitor it is on
static bool configured;             // it may be drawn in

static Buffer buffers[2];
static void *pool;                  // the memory of both
static size_t pool_bytes;
static int side, side_px;           // of the window, and of its buffers

// What the window shows, to send only what changes.
static struct {
  bool drawn;
  int left, top, frame, lean;
  bool flip;
  unsigned opacity;
} shown;

// ---------------------------------------------------------------- monitors

static void set_position(void *data, struct zxdg_output_v1 *details, int32_t x, int32_t y) {
  (void)details;
  Monitor *m = data;
  m->area.x = x; m->area.y = y;
}
static void set_size(void *data, struct zxdg_output_v1 *details, int32_t w, int32_t h) {
  (void)details;
  Monitor *m = data;
  m->area.w = w; m->area.h = h;
}
static void ignore_details(void *data, struct zxdg_output_v1 *details) { (void)data; (void)details; }
static void ignore_text(void *data, struct zxdg_output_v1 *details, const char *text) { (void)data; (void)details; (void)text; }
static const struct zxdg_output_v1_listener details_listener = {
  .logical_position = set_position, .logical_size = set_size, .done = ignore_details, .name = ignore_text, .description = ignore_text,
};

static void ignore_geometry(void *data, struct wl_output *output, int32_t x, int32_t y, int32_t w, int32_t h,
                            int32_t subpixel, const char *make, const char *model, int32_t transform) {
  (void)data; (void)output; (void)x; (void)y; (void)w; (void)h; (void)subpixel; (void)make; (void)model; (void)transform;
}
static void set_mode(void *data, struct wl_output *output, uint32_t flags, int32_t w, int32_t h, int32_t millihertz) {
  (void)output; (void)w; (void)h;
  Monitor *m = data;
  if (flags & WL_OUTPUT_MODE_CURRENT) m->area.hz = (millihertz + 500) / 1000;
}
static void ignore_done(void *data, struct wl_output *output) { (void)data; (void)output; }
static void ignore_scale(void *data, struct wl_output *output, int32_t scale) { (void)data; (void)output; (void)scale; }
static const struct wl_output_listener output_listener = {
  .geometry = ignore_geometry, .mode = set_mode, .done = ignore_done, .scale = ignore_scale,
};

static void ask_details(Monitor *m) {
  if (!output_manager || m->details) return;
  m->details = zxdg_output_manager_v1_get_xdg_output(output_manager, m->output);
  zxdg_output_v1_add_listener(m->details, &details_listener, m);
}

static Monitor *monitor_at(double x, double y) {
  for (Monitor *m = monitors; m; m = m->next)
    if (x >= m->area.x && x < m->area.x + m->area.w && y >= m->area.y && y < m->area.y + m->area.h) return m;
  return NULL;
}

bool screen_monitor_at(double x, double y, Area *area) {
  const Monitor *m = monitor_at(x, y);
  if (m) *area = m->area;
  return m != NULL;
}

// ---------------------------------------------------------------- the window

void screen_hide(void) {
  if (viewport) wp_viewport_destroy(viewport);
  if (layer) zwlr_layer_surface_v1_destroy(layer);
  if (surface) wl_surface_destroy(surface);
  viewport = NULL; layer = NULL; surface = NULL; home = NULL;
  configured = false;
  memset(&shown, 0, sizeof shown);
}

static void layer_configure(void *data, struct zwlr_layer_surface_v1 *l, uint32_t serial, uint32_t w, uint32_t h) {
  (void)data; (void)w; (void)h;
  zwlr_layer_surface_v1_ack_configure(l, serial);
  configured = true;
}
static void layer_closed(void *data, struct zwlr_layer_surface_v1 *l) { (void)data; (void)l; screen_hide(); }
static const struct zwlr_layer_surface_v1_listener layer_listener = { .configure = layer_configure, .closed = layer_closed };

static void open_window(Monitor *on) {
  screen_hide();
  home = on;
  surface = wl_compositor_create_surface(compositor);
  viewport = wp_viewporter_get_viewport(viewporter, surface);
  wp_viewport_set_destination(viewport, side, side);
  // Nothing lands on the pet: clicks go to whatever is under it.
  struct wl_region *nothing = wl_compositor_create_region(compositor);
  wl_surface_set_input_region(surface, nothing);
  wl_region_destroy(nothing);

  layer = zwlr_layer_shell_v1_get_layer_surface(layer_shell, surface, on->output, ZWLR_LAYER_SHELL_V1_LAYER_OVERLAY, "cutecursor");
  zwlr_layer_surface_v1_add_listener(layer, &layer_listener, NULL);
  zwlr_layer_surface_v1_set_size(layer, (uint32_t)side, (uint32_t)side);
  zwlr_layer_surface_v1_set_anchor(layer, ZWLR_LAYER_SURFACE_V1_ANCHOR_TOP | ZWLR_LAYER_SURFACE_V1_ANCHOR_LEFT);
  zwlr_layer_surface_v1_set_exclusive_zone(layer, -1);
  wl_surface_commit(surface);  // the first, without a picture, asks for leave to draw
}

static void buffer_release(void *data, struct wl_buffer *wl) { (void)wl; ((Buffer *)data)->busy = false; }
static const struct wl_buffer_listener buffer_listener = { buffer_release };

static Buffer *free_buffer(void) { return !buffers[0].busy ? &buffers[0] : !buffers[1].busy ? &buffers[1] : NULL; }

static bool make_buffers(void) {
  for (int i = 0; i < 2; i++) if (buffers[i].wl) wl_buffer_destroy(buffers[i].wl);
  memset(buffers, 0, sizeof buffers);
  if (pool) munmap(pool, pool_bytes);
  pool = NULL;

  int stride = side_px * 4, bytes = side_px * stride;
  pool_bytes = 2 * (size_t)bytes;
  int fd = memfd_create("cutecursor", MFD_CLOEXEC);
  if (fd < 0) return false;
  void *memory = MAP_FAILED;
  if (ftruncate(fd, 2 * bytes) == 0) memory = mmap(NULL, pool_bytes, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
  if (memory == MAP_FAILED) {
    close(fd);
    return false;
  }
  pool = memory;
  struct wl_shm_pool *shared = wl_shm_create_pool(shm, fd, 2 * bytes);
  for (int i = 0; i < 2; i++) {
    buffers[i].pixels = (uint32_t *)memory + i * side_px * side_px;
    buffers[i].wl = wl_shm_pool_create_buffer(shared, i * bytes, side_px, side_px, stride, WL_SHM_FORMAT_ARGB8888);
    wl_buffer_add_listener(buffers[i].wl, &buffer_listener, &buffers[i]);
  }
  wl_shm_pool_destroy(shared);
  close(fd);
  return true;
}

bool screen_resize(int size, int cell) {
  screen_hide();
  side = ((int)ceil(size * 1.36) + 1) / 2 * 2;  // room to lean
  side_px = (int)lround((double)side * cell / size);
  side_px += (side_px - cell) & 1;  // the same margin on either side
  return make_buffers();
}

// Where the window goes on the desktop: its top left corner.
static void find_corner(const Pet *pet, int *left, int *top) {
  double x = pet->x + pet->dx, y = pet->y - pet->lift;
  if (pet->attached) {  // its nose is the pointer
    bool sideways = pet->mode != REST;
    if (sideways) x += (pet->flip ? 1 : -1) * pet->size * 0.184;
    y += pet->size * (sideways ? 0.35 : 0.46);
  }
  *left = (int)lround(x) - side / 2;
  *top = (int)lround(y - pet->size * 0.907 - (side - pet->size) / 2);
}

void screen_show(const Pet *pet, const Sheet *sheet, unsigned opacity) {
  Monitor *on = monitor_at(pet->x, pet->y);
  if (!on) on = monitor_at(pet->px, pet->py);
  if (!on) on = home ? home : monitors;
  if (!on || !on->area.w) return;
  if (on != home) open_window(on);
  if (!configured) return;

  int left, top, lean = (int)lround(pet->lean / 4) * 4;
  find_corner(pet, &left, &top);
  left -= on->area.x;
  top -= on->area.y;
  bool moved = !shown.drawn || left != shown.left || top != shown.top;
  bool changed = !shown.drawn || pet->frame != shown.frame || pet->flip != shown.flip || lean != shown.lean || opacity != shown.opacity;
  if (moved) {
    zwlr_layer_surface_v1_set_margin(layer, top, 0, 0, left);
    shown.left = left; shown.top = top;
  }
  Buffer *buffer = changed ? free_buffer() : NULL;
  if (buffer) {
    paint(buffer->pixels, side_px, sheet, pet->frame, pet->flip, lean, opacity);
    buffer->busy = true;
    wl_surface_attach(surface, buffer->wl, 0, 0);
    wl_surface_damage_buffer(surface, 0, 0, side_px, side_px);
    shown.frame = pet->frame; shown.flip = pet->flip; shown.lean = lean; shown.opacity = opacity;
  }
  if (changed) shown.drawn = buffer != NULL;
  if (moved || buffer) wl_surface_commit(surface);
}

bool screen_unfinished(void) { return !surface || (configured && !shown.drawn && free_buffer()); }

// ---------------------------------------------------------------- the desktop

static void global_added(void *data, struct wl_registry *r, uint32_t id, const char *name, uint32_t version) {
  (void)data;
  if (!strcmp(name, wl_compositor_interface.name) && version >= 4) compositor = wl_registry_bind(r, id, &wl_compositor_interface, 4);
  else if (!strcmp(name, wl_shm_interface.name)) shm = wl_registry_bind(r, id, &wl_shm_interface, 1);
  else if (!strcmp(name, zwlr_layer_shell_v1_interface.name)) layer_shell = wl_registry_bind(r, id, &zwlr_layer_shell_v1_interface, 1);
  else if (!strcmp(name, wp_viewporter_interface.name)) viewporter = wl_registry_bind(r, id, &wp_viewporter_interface, 1);
  else if (!strcmp(name, zxdg_output_manager_v1_interface.name)) {
    output_manager = wl_registry_bind(r, id, &zxdg_output_manager_v1_interface, version < 3 ? version : 3);
    for (Monitor *m = monitors; m; m = m->next) ask_details(m);
  } else if (!strcmp(name, wl_output_interface.name)) {
    Monitor *m = calloc(1, sizeof *m);
    if (!m) return;
    m->id = id;
    m->output = wl_registry_bind(r, id, &wl_output_interface, version < 2 ? version : 2);
    m->next = monitors;
    monitors = m;
    wl_output_add_listener(m->output, &output_listener, m);
    ask_details(m);
  }
}

static void global_removed(void *data, struct wl_registry *r, uint32_t id) {
  (void)data; (void)r;
  Monitor **at = &monitors;
  while (*at && (*at)->id != id) at = &(*at)->next;
  Monitor *m = *at;
  if (!m) return;
  if (home == m) screen_hide();
  *at = m->next;
  if (m->details) zxdg_output_v1_destroy(m->details);
  wl_output_destroy(m->output);
  free(m);
}
static const struct wl_registry_listener registry_listener = { global_added, global_removed };

bool screen_open(void) {
  display = wl_display_connect(NULL);
  if (!display) {
    fprintf(stderr, "there is no Wayland display\n");
    return false;
  }
  wl_registry_add_listener(wl_display_get_registry(display), &registry_listener, NULL);
  wl_display_roundtrip(display);  // what there is
  wl_display_roundtrip(display);  // and what the monitors are like
  if (compositor && shm && layer_shell && viewporter && output_manager) return true;
  fprintf(stderr, "this compositor lacks something the pet needs, such as layer-shell\n");
  return false;
}

void screen_close(void) {
  screen_hide();
  wl_display_flush(display);
}

int screen_prepare(void) {
  while (wl_display_prepare_read(display) != 0) if (wl_display_dispatch_pending(display) < 0) return -1;
  wl_display_flush(display);
  return wl_display_get_fd(display);
}

bool screen_read(bool arrived) {
  if (!arrived) wl_display_cancel_read(display);
  else if (wl_display_read_events(display) < 0) return false;
  return wl_display_dispatch_pending(display) >= 0;
}
