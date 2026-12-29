// The clock sends only the blocks that the game marks. Here a second screen gets only those, and must always equal a full redraw, pixel for pixel:
// in every room and mission, by day and night, in rain and snow, while he walks, works, wires, fights and sleeps.
#include "gq_test.h"
#include "../lib/gamecore/src/dc.h"
#include <cstdio>
#include <cstdlib>
#include <cstring>

static uint16_t scr[GC_H][GC_W], full[GC_H][GC_W], strip[GC_STRIP_PIXELS];
static long g_blocks, g_ticks, g_allticks;
static int q(int k) { return (int)gc_query(k); }

static void push(void) {
  const uint32_t mask = gc_dirty_mask();
  int n = 0;
  for (int s = 0; s < GC_ROWS; s++) {
    if (!((mask >> s) & 1)) { CHECK(gc_dirty_cols(s) == 0); continue; }
    const uint32_t c = gc_dirty_cols(s);
    CHECK(c != 0 && c < 1024);
    for (int b = 0; b < 10;) {
      if (!((c >> b) & 1)) { b++; continue; }
      int e = b;
      while (e < 10 && ((c >> e) & 1)) e++;
      for (int i = 0; i < GC_STRIP_PIXELS; i++) strip[i] = 0xF81F;      // what is outside the range must not matter
      gc_render_part(s, strip, b * 24, e * 24);
      for (int r = 0; r < GC_STRIP_H; r++) std::memcpy(&scr[s * 16 + r][b * 24], strip + r * GC_W + b * 24, (size_t)(e - b) * 48);
      if (s > 0 && s < GC_ROWS - 1) n += e - b;
      b = e;
    }
  }
  gc_clear_dirty();
  CHECK(gc_dirty_mask() == 0);
  g_blocks += n; g_ticks++;
  if (n == 130) g_allticks++;
}

static void compare(const char* what) {
  for (int s = 0; s < GC_ROWS; s++) { gc_render_strip(s, strip); std::memcpy(full[s * 16], strip, sizeof(strip)); }
  for (int y = 0; y < GC_H; y++)
    for (int x = 0; x < GC_W; x++)
      if (scr[y][x] != full[y][x]) {
        std::printf("%s: pixel %d,%d is %04x, a full redraw gives %04x (area %d act %d phase %d minute %d)\n", what, x, y, scr[y][x], full[y][x], q(GQ_Q_HERO_AREA), q(GQ_Q_HERO_ACT), q(GQ_Q_PHASE), q(GQ_Q_MINUTE));
        std::exit(1);
      }
}

static int s_min = 10 * 60;
static uint32_t s_acc;
static void run(const char* what, int ticks, int every = 7) {
  for (int i = 0; i < ticks; i++) {
    s_acc += 33;
    if (s_acc >= 60000) { s_acc -= 60000; s_min = (s_min + 1) % 1440; }
    gc_set_clock(s_min / 60, s_min % 60, 1);
    gc_tick(33);
    push();
    if (i % every == 0) compare(what);
  }
}

static void share(const char* what) {
  std::printf("%-28s %5.1f %% of the room redrawn per tick, %ld full redraws in %ld ticks\n", what, 100.0 * (double)g_blocks / (double)(g_ticks * 130), g_allticks, g_ticks);
  g_blocks = g_ticks = g_allticks = 0;
}

int main() {
  gc_init(GC_SCENE_VILLAGE, 7, 0);
  gc_set_option(GC_OPT_CARD_PERIOD, 0);
  gc_set_option(GC_OPT_SLEEP_MODE, 1);
  gc_set_date(2026, 11, 16, 1, 0);
  gc_set_status(0, "IP 192.168.1.42");
  gc_set_live_weather(GQ_W_CLEAR, 215, 0);
  run("start", 300);
  gc_debug(GQ_DBG_ADD_RACKS, 40); gc_debug(GQ_DBG_ADD_PANELS, 34); gc_debug(GQ_DBG_ADD_TOWERS, 3); gc_debug(GQ_DBG_ADD_CLEANERS, 4);
  g_blocks = g_ticks = g_allticks = 0;
  // every kind of work, by day in all weathers and at night
  static const int JOBS[][2] = {{GQ_ACT_ROUNDS, 0}, {GQ_ACT_INSTALL, 0}, {GQ_ACT_COFFEE, 0}, {GQ_ACT_INSPECT, GQ_AREA_NET}, {GQ_ACT_INSPECT, GQ_AREA_WATER}, {GQ_ACT_INSPECT, GQ_AREA_ROOF},
                                {GQ_ACT_SHOP, 0}, {GQ_ACT_SHOP, 3}, {GQ_ACT_SHOP, 6}, {GQ_ACT_EVENT, 1}, {GQ_ACT_EVENT, 3}};
  static const char* NAME[] = {"rounds", "install", "coffee", "network room", "water plant", "farm", "store", "cables", "cleaner robot", "fire drill", "power blip"};
  static const int WX[4] = {GQ_W_CLEAR, GQ_W_RAIN, GQ_W_SNOW, GQ_W_WINDY};
  for (int j = 0; j < 11; j++) {
    s_min = j & 1 ? 21 * 60 : 11 * 60;
    gc_set_live_weather(WX[j & 3], 150 - j * 30, j & 1);
    gc_debug(GQ_DBG_FORCE_JOB, JOBS[j][0] | (JOBS[j][1] << 8));
    run(NAME[j], j == 1 ? 2600 : 1100);
    share(NAME[j]);
  }
  gc_set_live_weather(GQ_W_RAIN, 90, 0);
  s_min = 12 * 60;
  gc_debug(GQ_DBG_DELIVERY, 0); run("delivery", 1400); share("delivery in the rain");
  gc_debug(GQ_DBG_WATER_DOWN, 0); run("water down", 1400); share("water plant down");
  gc_debug(GQ_DBG_GLITCH, 1); run("rogue robot", 1000); share("rogue robot");
  for (int m = 1; m <= 5; m++) {
    gc_set_live_weather(m & 1 ? GQ_W_SNOW : GQ_W_CLOUDY, 90, 0);
    gc_debug(GQ_DBG_MISSION, m | (4321 << 3));
    gc_debug(GQ_DBG_MISSION_ROOM, 2 + m);
    run("mission", 700);
    gc_debug(GQ_DBG_MISSION_ROOM, q(GQ_Q_MISSION_ROOMS) - 1);
    run("mission, last room", 400);
    share("mission");
  }
  gc_debug(GQ_DBG_MISSION, 0);
  gc_debug(GQ_DBG_SHOW_CARD, 0); run("card", 330); share("info card");
  gc_set_depth(40); run("colour depth", 20);
  gc_set_live_weather(GQ_W_CLEAR, 90, GC_WXF_NIGHT);
  s_min = 23 * 60;
  gc_set_option(GC_OPT_SLEEP_MODE, 2); run("to bed", 1500); CHECK(q(GQ_Q_HERO_ABED) == 1); share("to bed");
  run("asleep", 300); share("asleep");
  std::printf("test_dirty ok\n");
  return 0;
}
