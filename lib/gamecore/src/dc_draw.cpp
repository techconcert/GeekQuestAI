// GeekQuestAI: pictures of the data center scene (r8, docs/DESIGN-R8.md). Strip 0 is the top bar (TLOPS, weather, temperature, clock),
// strips 1..13 the room, strip 14 the message band (what he is doing, the goal, IP address, date).
//
// The rules (dc_game.cpp) keep maps of ids and never think about pictures. Every tick gfx_scene() makes the list of everything in the room, from back to
// front, and scene_sign() hashes what each 24x16 block shows. Only blocks whose hash changed are drawn and sent. So everything that is drawn must come from
// the list, from the maps, or be mixed into the hash by the same function that draws it (flat() does both).
#include "dc.h"
#include "gfx.h"

#if defined(__GNUC__) && !defined(__clang__)
#pragma GCC optimize("O2")
#endif

static uint32_t s_ms;            // animation clock
static uint32_t s_page_ms;
static uint8_t  s_page;          // band page
static char     s_band[24];
static uint8_t  s_band_red;

enum { PG_STATUS, PG_GOAL, PG_IP, PG_DATE, PG_AP, PG_PASS, PG_FW, PG_COUNT };
#define PAGE_MS 4000
#define CARD_MS 7000

// ------------------------------------------------------------------ band and card state
static int page_ok(int pg) {
  switch (pg) {
    case PG_IP: return g_status[0][0] != 0;
    case PG_DATE: return g_clock_valid && D.year > 0;
    case PG_AP: return g_status[1][0] != 0;
    case PG_PASS: return g_status[2][0] != 0;
    case PG_FW: return g_status[3][0] != 0;
    default: return 1;
  }
}

static void band_update(void) {
  char t[24];
  t[0] = 0;
  int red = 0;
  switch (s_page) {
    case PG_GOAL: dc_goal_text(t, 24); break;
    case PG_IP: str_copy(t, g_status[0], 24); break;
    case PG_DATE: dc_date_text(t, 24); break;
    case PG_AP: str_copy(t, g_status[1], 24); break;
    case PG_PASS: str_copy(t, g_status[2], 24); break;
    case PG_FW: str_copy(t, g_status[3], 24); break;
    default: dc_status_text(t, 24); red = dc_alarm() != 0; break;
  }
  int same = red == s_band_red;
  for (int i = 0; same && i < 24; i++) { if (t[i] != s_band[i]) same = 0; if (!t[i]) break; }
  if (same) return;
  str_copy(s_band, t, 24);
  s_band_red = (uint8_t)red;
  g_dirty |= 1u << (GC_ROWS - 1);
}

void dc_show_card(void) { D.card_ms = CARD_MS; D.card_acc = 0; }
int dc_card_on(void) { return D.card_ms > 0; }

// ------------------------------------------------------------------ the scene: a list from back to front
#define ITEMS 150
struct Item { int16_t x, y; uint8_t id, key, pal, flip; };      // key: the screen row it stands on; pal 255: its own
enum { S_CABLES = 254 };                                      // not a sprite: the cables on the racks of row x
static_assert((int)S_COUNT < (int)S_CABLES, "sprite numbers fit a byte");
static Item s_it[ITEMS];
static uint8_t s_n;
static uint32_t s_sig[GC_ROWS - 2][GFX_BLKS];                 // what every block showed last
static uint32_t* s_new;                                       // set while signing: flat() mixes instead of drawing
static uint16_t s_blk[GC_ROWS];                               // dirty blocks per strip
static uint32_t s_scene_key;

static void add(int id, int x, int y, int key, int flip = 0, int pal = 255) {
  if (s_n >= ITEMS) return;
  if (key < 0) key = 0;
  if (key > 255) key = 255;
  int i = s_n++;
  for (; i > 0 && s_it[i - 1].key > key; i--) s_it[i] = s_it[i - 1];      // nearly sorted already
  Item* t = &s_it[i];
  t->x = (int16_t)x; t->y = (int16_t)y; t->id = (uint8_t)id; t->key = (uint8_t)key; t->pal = (uint8_t)pal; t->flip = (uint8_t)flip;
}

static uint32_t cell_hash(int a, int b) { uint32_t h = (uint32_t)(a * 73 + b * 151 + 7) * 2654435761u; return h ^ (h >> 15); }

static int outdoor(void) { return D.area == A_ROOF || D.area == A_DOCK || (D.area == A_MISSION && D.m_theme == 1); }
static int dark_out(void) { int h = D.s.minute / 60; return h >= 20 || h < 5; }

static int particles(void) {
  int wx = dc_wx();
  if (!outdoor()) return 0;
  return wx == GQ_W_RAIN || wx == GQ_W_STORM ? 1 : (wx == GQ_W_SNOW ? 2 : 0);
}

// The picture of a map cell. Lights, fans and pumps run in a phase of their own, so that never everything changes at once.
static void add_obj(int o, int tx, int ty) {
  const int x = tx * 16, y = ty * 16, key = y + 14;
  const uint32_t ph = cell_hash(tx, ty) & 2047;
  const int f2 = ((s_ms + ph) >> 9) & 1, f3 = (int)(((s_ms + ph) >> 9) % 3u);
  switch (o) {
    case T_RACK_EMPTY: add(S_RACK00, x, y, key); break;
    case T_RACK1_A: add(S_RACK10 + f3, x, y, key); break;
    case T_RACK2_A: add(S_RACK20 + (int)(((s_ms + ph) >> 8) % 3u), x, y, key); break;
    case T_RACK3_A: add(S_RACK30 + (int)(((s_ms + ph) >> 8) % 3u), x, y, key); break;
    case T_RACK_OFF: add(S_RACK40 + f2, x, y, key); break;
    case T_SWITCH_A: add(S_SWITCH0 + f3, x, y, key); break;
    case T_PATCH: add(S_PATCH, x, y, key); break;
    case T_CRATE: add(S_CRATE_SRV, x, y, key); break;
    case T_CRATE_PANEL: add(S_CRATE_PAN, x, y, key); break;
    case T_CRATE_TOWER: add(S_CRATE_TOW, x, y, key); break;
    case T_PALLET: add(S_PALLET, x, y, key); break;
    case T_SHELF_A: add(S_SHELF0, x, y, key); break;
    case T_SHELF_B: add(S_SHELF1, x, y, key); break;
    case T_COUNTER_L: add(S_COUNTER1, x, y, key); break;
    case T_COUNTER_R: add(S_COUNTER0, x, y, key); break;
    case T_SHOP_SIGN: add(S_SIGN, x, y, key); break;
    case T_TOWER_TOP_A:
      add(S_TOWER, x - 7, y, y + 30);
      if (!D.s.water_down) add(S_STEAM0 + (int)(((s_ms + ph) >> 9) % 3u), x - 4, y - 24 - (int)(((s_ms + ph) >> 8) % 6u), y + 31);
      break;
    case T_PUMP_OK: add(S_PUMP10 + (int)((s_ms >> 8) & 1), x, y, key); break;
    case T_PUMP_BAD: add(S_PUMP00 + (int)((s_ms >> 8) & 1), x, y, key); break;
    case T_PIPE_H: add(S_PIPE_H, x, y, key); break;
    case T_PIPE_V: add(S_PIPE_V, x, y, key); break;
    case T_VALVE: add(S_VALVE0, x, y, key); break;
    case T_VALVE_OK: add(S_VALVE1, x, y, key); break;
    case T_SOLAR_OK: add(S_SOLAR, x, y, key); break;
    case T_SOLAR_DIRTY: add(S_SOLAR_DIRTY, x, y, key); break;
    case T_SOLAR_CRACK: add(S_SOLAR_CRACK, x, y, key); break;
    case T_MOUNT: add(S_SOLAR_MOUNT, x, y, key); break;
    case T_INVERTER: add(S_INVERTER, x, y, key); break;
    case T_AC: add(S_AC0 + (int)(((s_ms + ph) >> 7) & 1), x, y, key); break;
    case T_PARAPET: add(S_FENCE_H, x, y, key); break;
    case T_FENCE: add((tx == 0 || tx == GC_COLS - 1) && ty > 2 && ty < 13 ? S_FENCE_V : S_FENCE_H, x, y, key); break;
    case T_COT_L: add(S_COT, x, y, key); break;
    case T_DESK: add(tx == 6 ? S_LAPTOP0 + f2 * (S_LAPTOP1 - S_LAPTOP0) : S_DESK0 + f2 * (S_DESK1 - S_DESK0), x, y, key); break;
    case T_COFFEE: add(S_COFFEE0 + f2 * (S_COFFEE1 - S_COFFEE0), x, y, key); break;
    case T_PLANT: add(S_PLANT, x, y, key); break;
    case T_CHARGER: add(S_CHARGER, x, y, key); break;
    case T_JBOX: add(S_JBOX0, x, y, key); break;
    case T_JBOX_OK: add(S_JBOX1, x, y, key); break;
    case T_SPOOL: add(S_SPOOL, x, y, key); break;
    case T_CONE: add(S_CONE, x, y, key); break;
    case T_BARREL: add(D.area == A_OFFICE ? S_COOLER : S_BARREL, x, y, key); break;
    case T_CONSOLE: add(S_CONSOLE0, x, y, key); break;
    case T_CONSOLE_OK: add(S_CONSOLE1, x, y, key); break;
    case T_FLOOR_1: case T_FLOOR_2: case T_FLOOR_3: case T_FLOOR_4: break;      // the number of the floor: flat()
    default: break;                                                            // the second halves of large things
  }
}

static void add_robot(const DcRobot* r) {
  static const uint8_t ID[5] = {S_CRATEBOT0, S_SWEEPER0, S_SPIDER0, S_DRONE0, S_OVERSEER0};
  static const uint8_t STEP[5] = {S_CRATEBOT1 - S_CRATEBOT0, S_SWEEPER1 - S_SWEEPER0, S_SPIDER1 - S_SPIDER0, S_DRONE1 - S_DRONE0, S_OVERSEER1 - S_OVERSEER0};
  const int k = r->kind > 4 ? 0 : r->kind, x = r->x + (r->glitch ? (int)((s_ms >> 6) & 1) : 0);
  const int f = k == RB_DRONE ? (int)((s_ms >> 6) & 1) : (r->anim >> 3) & 1;
  const int bob = k == RB_DRONE ? (int)((s_ms >> 9) & 1) : 0, key = r->y + 15;
  add(ID[k] + f * STEP[k], x, r->y - bob, key, r->dir == DIR_RIGHT, r->glitch && k != RB_OVERSEER ? (int)PL_ROGUE : 255);
  if (r->flash) add(S_SPARK0 + (r->flash & 1), r->x - 1, r->y - 6, key + 1);
  else if (r->glitch && D.hemote < 0 && ((s_ms >> 9) & 1)) add(S_ALERT, r->x + 2, r->y - (k == RB_OVERSEER ? 44 : 32), key + 1);
}

static void add_hero(void) {
  static const uint8_t cycle[4] = {0, 1, 0, 2};
  const int x = D.hx, y = D.hy, key = y + 15, right = D.hdir == DIR_RIGHT, row = right ? (int)DIR_LEFT : (int)D.hdir;
  int id = S_HERO_D0 + row * 3 + cycle[D.hstep & 3], flip = right;
  switch (D.hpose) {
    case POSE_BED: {
      const int z = (int)((s_ms >> 9) % 3u);
      add(S_HERO_BED, 10 * 16, 4 * 16, 4 * 16 + 15);
      add(S_ZZZ, 10 * 16 + 10 + z * 3, 4 * 16 - 16 - z * 3, 4 * 16 + 16);
      return;
    }
    case POSE_SIT: id = S_HERO_SIT; flip = 0; break;
    case POSE_HURT: id = S_HERO_HURT; flip = 0; break;
    case POSE_CHEER: id = (s_ms >> 8) & 1 ? S_HERO_CHEER : S_HERO_D0; flip = 0; break;
    case POSE_WORK: if ((s_ms >> 8) & 1) id = S_HERO_WD + row; else id = S_HERO_D0 + row * 3; break;
    default: if (D.hitem >= 0) id = S_HERO_CD0 + row * 3 + cycle[D.hstep & 3]; break;
  }
  add(id, x, y, key, flip);
  if (D.hitem >= 0) {
    int it = D.hitem == I_CARRY_PANEL ? S_CARRY_PANEL : (D.hitem == I_CARRY_SERVER ? S_CARRY_SERVER : S_CARRY_CRATE);
    add(it, x, y - 20 + (D.hitem == I_CARRY_SERVER ? 0 : -1) + (D.hstep & 1), key);
  } else if (D.hemote >= 0) {
    int e;
    switch (D.hemote) {
      case I_WRENCH: e = S_B_WRENCH; break;
      case I_SNIPS: e = S_B_SNIPS; break;
      case I_BROOM: e = S_B_BROOM; break;
      case I_CUP: e = S_B_CUP; break;
      case I_CLIPBOARD: e = S_B_CLIP; break;
      case I_BOLT: e = S_B_BOLT; break;
      case I_ALERT: e = S_ALERT; break;
      default: e = S_B_DOTS; break;
    }
    int ex = x + 11;
    if (ex > GC_W - 17) ex = x - 12;
    add(e, ex, y - 23 - (int)((s_ms >> 9) & 1), 255);
  }
}

static void gfx_scene(void) {
  s_n = 0;
  if (D.curtain || D.card_ms) return;
  const int farm = D.area == A_ROOF;
  if (farm) {                                                   // the sky: sun or moon, clouds, the hills with the town, wind turbines
    const int m = D.s.minute, wx = dc_wx(), night = dark_out();
    const int span = night ? (m >= 20 * 60 ? m - 20 * 60 : m + 4 * 60) : m - 5 * 60;      // 0..540 or 900
    if (wx <= GQ_W_CLOUDY || wx == GQ_W_WINDY) add(night ? S_MOON : S_SUN, span * 214 / (night ? 540 : 900), 17, 0);
    const int nc = wx <= GQ_W_CLEAR ? 2 : 4, speed = wx == GQ_W_WINDY ? 6 : 8;
    for (int k = 0; k < nc; k++) add(S_CLOUD0 + (k & 1), (int)(((s_ms >> speed) + (uint32_t)k * 83u) % 290u) - 45, 15 + (k * 5) % 9, 1);
    for (int k = 0; k < 2; k++) add(S_MILL0 + (int)(((s_ms >> (wx == GQ_W_WINDY ? 6 : 7)) + (uint32_t)k) % 3u), k ? 188 : 74, 46, 2);
    add(S_SKYLINE, 0, 48, 3); add(S_SKYLINE, 120, 48, 3);
  }
  for (int y = 1; y <= 13; y++) {
    for (int x = 0; x < GC_COLS; x++) {
      const int g = g_ground[y][x], o = g_obj[y][x], px = x * 16, py = y * 16;
      if (g == T_DOOR) {
        if (y == 13) add(S_DOOR_S, px, py, py - 2);
        else if (y == 2) add(S_DOOR, px, py, py + 14);
        else add(S_DOOR_E, px, py, py + 14);
      } else if (g == T_ELEVATOR) add(S_LIFT, px, py, py + 14);
      else if (g == T_STAIRS) add(S_STAIRS, px, py, py - 2);
      else if (g == T_GATE) add(S_GATE, px, py, py + 1);
      if (o != T_NONE) add_obj(o, x, y);
      else if (farm && y > 2 && y < 13 && g == T_GRASS) {
        const uint32_t h = cell_hash(x + D.fscr * 31, y) >> 8;
        if (h % 5u == 0) add(S_FLOWER0 + (int)((h >> 5) % 3u), px, py, py);
      }
    }
    if (D.area == A_HALL && (y == 4 || y == 7 || y == 10)) add(S_CABLES, (y - 4) / 3, 0, y * 16 + 14);
  }
  switch (D.area) {
    case A_DOCK:
      add(S_SHUTTER, 8 * 16, 2 * 16, 40);
      if (D.truck) add(S_TRUCK, D.truck_x, 9 * 16, 9 * 16 + 29);
      break;
    case A_OFFICE:
      add(S_WINDOW, 4 * 16, 32, 40); add(S_WINDOW, 9 * 16, 32, 40); add(S_BOARD, 182, 32, 40); add(S_POSTER, 40, 32, 40);
      break;
    case A_ROOF: {
      const int base = D.fscr * DC_CLEANERS_PER_SCREEN;
      for (int k = 0; k < DC_CLEANERS_PER_SCREEN && base + k < D.s.cleaners; k++) {      // little cleaner robots patrol the lanes between the panel rows
        const int ph = (int)(((s_ms >> 6) + (uint32_t)k * 93u) % 400u), x = 20 + (ph < 200 ? ph : 400 - ph), y = (5 + k * 3) * 16 - 2;
        add(S_CLEANER0 + (int)((s_ms >> 7) & 1), x, y, y + 13, ph < 200);
      }
      break;
    }
    default: break;
  }
  for (int i = 0; i < DC_ROBOTS; i++) if (D.rb[i].on && D.rb[i].area == D.area) add_robot(&D.rb[i]);
  add_hero();
}

// ------------------------------------------------------------------ signing and drawing with the same code
static void mix(int x0, int y0, int x1, int y1, uint32_t h) {
  int a = (y0 >> 4) - 1, b = ((y1 - 1) >> 4) - 1;
  if (x0 < 0) x0 = 0;
  if (x1 > GC_W) x1 = GC_W;
  if (x0 >= x1 || y0 >= y1) return;
  if (a < 0) a = 0;
  if (b > GC_ROWS - 3) b = GC_ROWS - 3;
  const int c = (x0 * 171) >> 12, d = ((x1 - 1) * 171) >> 12;                     // / GFX_BLK (exact below 1000 or so; the clock has no quick divide)
  for (; a <= b; a++) { uint32_t* p = s_new + a * GFX_BLKS; for (int i = c; i <= d; i++) p[i] = (p[i] ^ h) * 16777619u + 5u; }
}

// A rectangle on the floor or a wall: drawn, or mixed into the signature.
static void flat(uint16_t* out, int y0, int x, int y, int w, int h, uint32_t rgb, int tinted = 1) {
  if (w <= 0 || h <= 0) return;
  if (s_new) { mix(x, y, x + w, y + h, rgb ^ (uint32_t)(x * 40503 + y * 9973 + w * 271 + h * 31)); return; }
  if (y >= y0 + GC_STRIP_H || y + h <= y0 || x >= g_cx1 || x + w <= g_cx0) return;
  gfx_fill(out, y0, x, y, w, h, gfx_rgb(rgb, tinted));
}

static void shade(uint16_t* out, int y0, int x, int y, int w, int h) {
  if (s_new) mix(x, y, x + w, y + h, 0xDA2Cu);
  else gfx_dark(out, y0, x, y, w, h);
}

static const uint32_t WIRE[3][2] = {{0x5CB4FF, 0x2C64BC}, {0xFFDC54, 0xC08A20}, {0xFF6458, 0xB02C40}};      // the lit and the dark side

static void wire_h(uint16_t* out, int y0, int xa, int xb, int y, int k) { flat(out, y0, xa, y, xb - xa, 1, WIRE[k][0], 0); flat(out, y0, xa, y + 1, xb - xa, 1, WIRE[k][1], 0); }
static void wire_v(uint16_t* out, int y0, int x, int ya, int yb, int k) { flat(out, y0, x, ya, 1, yb - ya, WIRE[k][0], 0); flat(out, y0, x + 1, ya, 1, yb - ya, WIRE[k][1], 0); }

// Where the cable of rack slot i (any floor) runs: from its rack along the tray on the racks to the aisle, then up the aisle to the wall.
static void cable_at(int i, int* sx, int* ty, int* ax, int* k) {
  const int rx = dc_rack_x(i) * 16;
  *k = i % 3;
  *sx = rx + 3 + *k * 4; *ty = dc_rack_y(i) * 16 - 11 + *k * 2; *ax = 7 * 16 + (rx < 7 * 16 ? 1 : 9) + *k * 2;
}

static void cables_row(uint16_t* out, int y0, int r) {      // on the racks of row r
  int lo[3] = {999, 999, 999}, hi[3] = {-1, -1, -1};
  const int top = (4 + r * 3) * 16 - 11;
  if (!s_new && (top >= y0 + GC_STRIP_H || top + 9 <= y0)) return;
  for (int j = r * 10; j < r * 10 + 10; j++) {
    const int i = D.floor * DC_RACKS + j, live = i == D.wire_slot;
    if (!(g_rack[i] & RK_WIRED) && !live) continue;
    int sx, ty, ax, k;
    cable_at(i, &sx, &ty, &ax, &k);
    if (live && !D.wire_stage) continue;
    int end = ax;
    if (live && D.wire_stage == 1) { const int hc = D.hx + 8; end = sx < ax ? (hc < sx ? sx : (hc > ax ? ax : hc)) : (hc > sx ? sx : (hc < ax ? ax : hc)); }
    wire_v(out, y0, sx, ty, top + 8, k);
    if (live) wire_h(out, y0, end < sx ? end : sx, (end < sx ? sx : end) + 2, ty, k);
    else {
      if (sx < lo[k]) lo[k] = sx;
      if (sx > hi[k]) hi[k] = sx;
    }
  }
  for (int k = 0; k < 3; k++) {                              // one line per colour and side of the aisle
    if (hi[k] < 0) continue;
    const int al = 7 * 16 + 1 + k * 2, ar = al + 8;
    if (lo[k] < 7 * 16) wire_h(out, y0, lo[k], al + 2, top + k * 2, k);
    if (hi[k] >= 7 * 16) wire_h(out, y0, ar, hi[k] + 2, top + k * 2, k);
  }
}

static void hall_flat(uint16_t* out, int y0) {
  if (!s_new && (g_cx0 >= 128 || g_cx1 <= 86)) return;       // the aisle and the number are elsewhere
  int deep[2][3] = {{0, 0, 0}, {0, 0, 0}}, most = 0;
  for (int j = 0; j < DC_RACKS; j++) {
    const int i = D.floor * DC_RACKS + j, live = i == D.wire_slot && D.wire_stage == 2;
    if (!(g_rack[i] & RK_WIRED) && !live) continue;
    int sx, ty, ax, k;
    cable_at(i, &sx, &ty, &ax, &k);
    if (live) {                                              // he pulls it up the aisle
      int t = D.hy + 12 < 48 ? 48 : D.hy + 12;
      wire_v(out, y0, ax, t > ty ? ty : t, ty + 2, k);
      continue;
    }
    int* p = &deep[sx > 7 * 16][k];
    if (ty + 2 > *p) *p = ty + 2;
    if (*p > most) most = *p;
  }
  if (most) {                                                // the channel in the floor
    flat(out, y0, 112, 48, 1, most - 44, 0x3B4668); flat(out, y0, 127, 48, 1, most - 44, 0xCCD6F0); flat(out, y0, 113, 48, 14, most - 45, 0x232C48); flat(out, y0, 112, most + 3, 16, 1, 0xCCD6F0);
    for (int y = 52; y < most; y += 16) flat(out, y0, 113, y, 14, 1, 0x3B4668);
  }
  for (int side = 0; side < 2; side++)
    for (int k = 0; k < 3; k++) if (deep[side][k]) wire_v(out, y0, 7 * 16 + 1 + side * 8 + k * 2, 48, deep[side][k], k);
  // the number of the floor beside the lift
  if (g_obj[2][5] >= T_FLOOR_1 && g_obj[2][5] <= T_FLOOR_4) {
    static const uint32_t ACC[4] = {0x2FF0D0, 0xB07CFF, 0xFFB030, 0x7CF04A};
    flat(out, y0, 86, 23, 16, 17, 0x0E1226, 0); flat(out, y0, 87, 24, 14, 15, ACC[D.floor & 3], 0); flat(out, y0, 88, 25, 12, 13, 0x0E1226, 0);
    if (!s_new) { char t[2] = {(char)('1' + D.floor), 0}; gfx_text(out, y0, 94 - gfx_width(t, FACE_MID) / 2, 24, t, FACE_MID, gfx_rgb(ACC[D.floor & 3], 0)); }
  }
}

static void net_wires(uint16_t* out, int y0) {               // the weave between the switches and the patch panel
  if (s_new) { uint32_t n = 0; for (int i = 0; i < DC_ALL_RACKS; i++) n = n * 31 + (g_rack[i] & RK_PATCHED); mix(46, 48, 194, 68, n); return; }
  if (y0 + GC_STRIP_H <= 48 || y0 >= 68 || g_cx0 >= 194 || g_cx1 <= 46) return;
  gfx_fill(out, y0, 46, 48, 148, 20, gfx_rgb(0x0E1226, 1));
  uint16_t c[3];
  for (int k = 0; k < 3; k++) c[k] = gfx_rgb(WIRE[k][0], 0);
  for (int i = 0; i < DC_ALL_RACKS; i++) {
    if (!(g_rack[i] & RK_PATCHED)) continue;
    const int sx = 50 + i * 139 / (DC_ALL_RACKS - 1), px = 50 + ((i * 7) % DC_ALL_RACKS) * 139 / (DC_ALL_RACKS - 1), my = 50 + (i % 7) * 2, k = i % 3;
    gfx_fill(out, y0, sx, 48, 1, my - 48, c[k]);
    gfx_fill(out, y0, sx < px ? sx : px, my, (sx < px ? px - sx : sx - px) + 1, 1, c[k]);
    gfx_fill(out, y0, px, my, 1, 68 - my, c[k]);
  }
}

static void farm_wires(uint16_t* out, int y0) {              // from every panel row down to the inverter
  for (int r = 0; r < 3; r++) {
    int last = -1;
    for (int k = 0; k < 10; k++) { int gi = D.fscr * DC_PANELS + r * 10 + k; if (g_panel[gi] || gi < D.s.pslots) last = k; }
    if (last < 0) continue;
    const int y = dc_panel_y(r * 10) * 16 + 14, x0 = dc_panel_x(r * 10) * 16 + 2, vx = 13 * 16 + 3 + r * 3;
    shade(out, y0, x0, y + 2, vx - x0, 1);
    wire_h(out, y0, x0, vx + 2, y, r); wire_v(out, y0, vx, y, 12 * 16 + 4, r);
  }
}

static uint32_t lerp(uint32_t a, uint32_t b, int t, int n) {
  uint32_t r = 0;
  for (int s = 0; s < 24; s += 8) { int p = (a >> s) & 255, q = (b >> s) & 255; r |= (uint32_t)(p + (q - p) * t / n) << s; }
  return r;
}

static void sky_colours(uint32_t* top, uint32_t* low) {
  const int h = D.s.minute / 60, wx = dc_wx();
  if (h >= 20 || h < 5) { *top = 0x0A1034; *low = 0x2C3C7C; }
  else if (wx == GQ_W_RAIN || wx == GQ_W_STORM || wx == GQ_W_FOG || wx == GQ_W_SNOW) { *top = 0x7486A4; *low = 0xB4C2D2; }
  else if (h < 7) { *top = 0x6C7CC8; *low = 0xFFC49C; }
  else if (h >= 18) { *top = 0x5C4C9C; *low = 0xFF9C64; }
  else { *top = 0x3C94EC; *low = 0xBCE8FF; }
}

static int tex_of(int g, int y) {
  if (y <= 2 || (D.area == A_NET && y <= 4)) {
    switch (D.area) {
      case A_HALL: return TX_W_HALL0 + (D.floor & 3);
      case A_NET: return TX_W_HALL0;
      case A_DOCK: return TX_W_DOCK;
      case A_WATER: return TX_W_PLANT;
      case A_OFFICE: return TX_W_OFFICE;
      case A_STORE: return TX_W_STORE;
      case A_MISSION: return D.m_theme == 0 ? TX_W_PIPE : (D.m_theme == 2 ? TX_W_DUCT : TX_W_HALL2);
      default: break;
    }
  }
  switch (g) {
    case T_FLOOR: return TX_HALL;
    case T_VENT: return TX_VENT;
    case T_CONCRETE: return D.area == A_WATER ? TX_PLANTF : (D.area == A_MISSION ? TX_PIPEF : TX_CONC);
    case T_GRAVEL: return TX_GRAVEL;
    case T_CARPET: return TX_WOODF;
    case T_ASPHALT: case T_ROADLINE: return TX_ASPH;
    case T_WATER_A: return TX_POOL;
    case T_STORE_FLOOR: return TX_STOREF;
    case T_DUCT: return TX_DUCTF;
    case T_GRASS: case T_GATE: return TX_GRASS;
    default: return D.area == A_OFFICE ? TX_CAP_WOOD : (D.area == A_STORE ? TX_CAP_WARM : (D.area == A_WATER ? TX_CAP_PLANT : TX_CAP));
  }
}

static void ground(uint16_t* out, int s) {
  const int y0 = s * GC_STRIP_H;
  uint32_t top = 0, low = 0;
  int sky = 0;
  for (int x = 0; x < GC_COLS;) {
    const int g = g_ground[s][x];
    int n = 1;
    while (x + n < GC_COLS && g_ground[s][x + n] == g) n++;
    if (g == T_SKY && outdoor()) {
      if (!sky) { sky_colours(&top, &low); sky = 1; }
      if (s_new) mix(x * 16, y0, (x + n) * 16, y0 + 16, top * 31 + low);
      else {
        const int H = D.area == A_ROOF ? 32 : 208;
        for (int r = 0; r < GC_STRIP_H; r++) gfx_fill(out, y0, x * 16, y0 + r, n * 16, 1, gfx_rgb(lerp(top, low, y0 + r - 16, H), 0));
      }
    } else {
      const int t = tex_of(g, s);
      const int u = t == TX_POOL && !D.s.water_down ? (int)(((s_ms + (uint32_t)s * 100u) >> 8) & 31u) : 0;      // each strip of the pool moves at its own time
      if (s_new) mix(x * 16, y0, (x + n) * 16, y0 + 16, (uint32_t)(t * 64 + u + 1));
      else gfx_tex(out, y0, x * 16, y0, n * 16, 16, t, x * 16 + u, (y0 - 16) + (t == TX_POOL ? (u >> 2) : 0));
    }
    x += n;
  }
}

static void flats(uint16_t* out, int y0) {
  const int in = D.area != A_ROOF && !(D.area == A_MISSION && D.m_theme == 1);
  if (in) { const int y = D.area == A_NET ? 80 : 48; shade(out, y0, 0, y, GC_W, 5); shade(out, y0, 0, y, GC_W, 2); }      // the shadow of the back wall
  switch (D.area) {
    case A_HALL: hall_flat(out, y0); break;
    case A_NET: net_wires(out, y0); break;
    case A_ROOF: farm_wires(out, y0); break;
    case A_DOCK:                                             // a loading bay, the kerb and the middle of the road
      for (int k = 0; k < 5; k++) flat(out, y0, 126 + k * 17, 54, 2, 66, 0xF9CF3F);
      flat(out, y0, 126, 118, 70, 2, 0xF9CF3F);
      flat(out, y0, 0, 144, GC_W, 2, 0xE4E4EA); flat(out, y0, 0, 146, GC_W, 2, 0x6C6C80);
      for (int x = 4; x < GC_W; x += 32) flat(out, y0, x, 199, 18, 3, 0xF9CF3F);
      break;
    case A_WATER:                                            // the rim of the pool
      flat(out, y0, 0, 141, GC_W, 4, 0xF4FFFE); flat(out, y0, 0, 145, GC_W, 2, 0x7CACB4); shade(out, y0, 0, 147, GC_W, 4);
      break;
    case A_OFFICE: {
      uint32_t top, low;
      sky_colours(&top, &low);
      for (int k = 0; k < 2; k++) { const int x = k ? 144 : 64; flat(out, y0, x, 22, 32, 8, lerp(top, low, 1, 3), 0); flat(out, y0, x, 30, 32, 9, low, 0); }
      flat(out, y0, 44, 112, 104, 74, 0x0C3440); flat(out, y0, 45, 113, 102, 72, 0x38BCA4); flat(out, y0, 48, 116, 96, 66, 0xF6F1E4); flat(out, y0, 50, 118, 92, 62, 0x1C8C84);      // the rug
      for (int x = 56; x < 136; x += 14) { flat(out, y0, x, 124, 6, 2, 0x38BCA4); flat(out, y0, x, 172, 6, 2, 0x38BCA4); }
      break;
    }
    case A_MISSION:
      if (D.m_theme != 1) break;                             // the front of the building under the roof
      flat(out, y0, 14, 206, 212, 4, 0xF4E0C0); flat(out, y0, 14, 210, 212, 1, 0x5C4440); flat(out, y0, 16, 211, 208, 13, 0xA8846C);
      for (int x = 26; x < 216; x += 18) { flat(out, y0, x, 214, 8, 10, 0x5C4440); flat(out, y0, x + 1, 215, 6, 9, (x / 18) % 3 ? 0x9CCCFA : 0xFFE49A, 0); }
      flat(out, y0, 14, 48, 3, 158, 0xF4E0C0); flat(out, y0, 223, 48, 3, 158, 0xC8A484);
      break;
    default: break;
  }
}

static int drop(int i, int kind, int* x, int* y) {            // rain or snow, one flake or drop
  const uint32_t t = s_ms / 50u;
  if (kind == 1) { *y = (int)((i * 97u + t * 11u) % 214u) + 12; *x = (i * 61 + i * i * 7 + 480 - *y / 4) % 240; return 5; }
  *y = (int)((i * 97u + t) % 208u) + 16; *x = (int)((i * 61u + ((t / 8u + (uint32_t)i) & 3u)) % 240u);
  return 2;
}

#define DROPS 26
static uint8_t s_drop[DROPS][2];                             // where they are this tick: scene_sign() works it out, dc_render() draws it
static uint8_t s_top[ITEMS], s_end[ITEMS];                   // the rows each item covers, to skip it quickly

static void scene_sign(void) {
  uint32_t now[(GC_ROWS - 2) * GFX_BLKS];
  for (int i = 0; i < (GC_ROWS - 2) * GFX_BLKS; i++) now[i] = 0;
  uint32_t key = (uint32_t)(D.area | (D.floor << 4) | (D.fscr << 6) | (D.m_theme << 8)) * 4u + (D.curtain ? 1u : 0u) + (D.card_ms ? 2u : 0u);
  if (D.card_ms) key = key * 31u + D.tlops_shown + (uint32_t)dc_alarm() * 7919u + D.pw_pct * 131u + D.cl_pct * 17u;
  if (key != s_scene_key) { s_scene_key = key; gc_mark_all_dirty(); }
  if (D.curtain || D.card_ms) return;
  s_new = now;
  for (int s = 1; s < GC_ROWS - 1; s++) ground(0, s);
  flats(0, 0);
  for (int i = 0; i < s_n; i++) {
    const Item* t = &s_it[i];
    if (t->id == S_CABLES) { cables_row(0, 0, t->x); continue; }
    int b[4];
    gfx_box(t->id, t->x, t->y, t->flip, b);
    s_top[i] = (uint8_t)(b[1] < 0 ? 0 : b[1]); s_end[i] = (uint8_t)(b[3] < 0 ? 0 : (b[3] > 255 ? 255 : b[3]));
    mix(b[0], b[1], b[2], b[3], ((uint32_t)t->id << 24) ^ ((uint32_t)t->pal << 16) ^ ((uint32_t)(uint16_t)t->x * 517u) ^ ((uint32_t)(uint16_t)t->y * 263u) ^ ((uint32_t)t->flip << 31));
  }
  const int kind = particles();
  for (int i = 0; kind && i < DROPS; i++) { int x, y, h = drop(i, kind, &x, &y); s_drop[i][0] = (uint8_t)x; s_drop[i][1] = (uint8_t)y; mix(x, y, x + 2, y + h, (uint32_t)(x * 311 + y)); }
  if (outdoor()) { const uint32_t n = dark_out() ? 77u : 1u; for (int i = 0; i < (GC_ROWS - 2) * GFX_BLKS; i++) now[i] += n; }
  s_new = 0;
  for (int s = 0; s < GC_ROWS - 2; s++)
    for (int b = 0; b < GFX_BLKS; b++) {
      const uint32_t v = now[s * GFX_BLKS + b];
      if (v != s_sig[s][b]) { s_sig[s][b] = v; s_blk[s + 1] = (uint16_t)(s_blk[s + 1] | (1u << b)); }
    }
}

uint32_t dc_dirty_cols(int s) { return s_blk[s]; }
uint32_t dc_dirty_strips(void) { uint32_t m = 0; for (int s = 0; s < GC_ROWS; s++) if (s_blk[s]) m |= 1u << s; return m; }
void dc_clear_dirty(void) { for (int s = 0; s < GC_ROWS; s++) s_blk[s] = 0; }

// ------------------------------------------------------------------ top bar
static const uint8_t WX_ID[GQ_W_COUNT] = {S_WX0, S_WX1, S_WX2, S_WX3, S_WX4, S_WX5, S_WX6};
static uint32_t pct_rgb(int p) { return p >= 100 ? 0x35E07A : (p >= 70 ? 0xFFC83C : 0xFF4A4A); }

static int temp_text(char* tb) {
  int tv = D.live_temp10, n = 0;
  if (D.live_flags & GC_WXF_FAHRENHEIT) tv = tv * 9 / 5 + 320;
  tv = (tv + (tv < 0 ? -5 : 5)) / 10;
  if (tv < -99) tv = -99;
  if (tv > 199) tv = 199;
  if (tv < 0) { tb[n++] = '-'; tv = -tv; }
  fmt_uint(tb + n, (uint32_t)tv);
  return str_len(tb);
}

static void hud(uint16_t* out) {
  const int y0 = 0, alarm = dc_alarm();
  gfx_fill(out, y0, 0, 0, GC_W, 16, 0);
  // right side, from the right: clock, temperature with its icon
  char t[6] = {'-', '-', ':', '-', '-', 0};
  if (g_clock_valid) {
    t[0] = (char)('0' + g_hour / 10); t[1] = (char)('0' + g_hour % 10);
    t[3] = (char)('0' + g_min / 10); t[4] = (char)('0' + g_min % 10);
  }
  int x = GC_W - 1 - gfx_width(t, FACE_BIG);
  gfx_text(out, y0, x, 0, t, FACE_BIG, D.clock_approx ? g_ui[P_GREY] : 0xFFFF);
  const int w = dc_wx();
  if (w >= 0) {
    char tb[6];
    temp_text(tb);
    x -= 10 + gfx_width(tb, FACE_BIG);
    const uint16_t tc = (D.live_flags & GC_WXF_STALE) ? g_ui[P_GREY] : 0xFFFF;
    const int dx = gfx_text(out, y0, x, 0, tb, FACE_BIG, tc);
    gfx_fill(out, y0, dx, 1, 4, 4, tc); gfx_fill(out, y0, dx + 1, 2, 2, 2, 0);      // the degree ring
    x -= 18;
    gfx_spr(out, y0, x, 0, w == GQ_W_CLEAR && (D.live_flags & GC_WXF_NIGHT) ? (int)S_WX7 : (int)WX_ID[w], 0);
  }
  if (D.net == GC_NET_OFFLINE) { x -= 7; gfx_text(out, y0, x, 0, "!", FACE_BIG, gfx_rgb(0xFF4A4A, 0)); }
  const int room = x - 3;                                     // where the left side has to end
  if ((s_ms / 4000u) & 1u) {                                  // every other few seconds: the power and water balance
    char pb[6];
    int pn = D.pw_pct < D.cl_pct ? D.pw_pct : D.cl_pct;
    fmt_uint(pb, (uint32_t)(pn > 999 ? 999 : pn));
    str_cat(pb, str_len(pb), "%", 6);
    const int tw = gfx_width(pb, FACE_MID);
    int bw = room - 24 - tw - 4;
    if (bw > 58) bw = 58;
    for (int k = 0; k < 2; k++) {
      const int p = k ? D.cl_pct : D.pw_pct, w1 = (p > 100 ? 100 : p) * (bw - 2) / 100, yy = k * 8;
      draw_text(out, y0, 2, yy, k ? "H2O" : "PWR", g_ui[P_WHITE], 1, 0);
      gfx_fill(out, y0, 23, yy, bw, 7, gfx_rgb(0x39456A, 0)); gfx_fill(out, y0, 24, yy + 1, bw - 2, 5, gfx_rgb(0x0E1226, 0));
      const uint32_t c = pct_rgb(p);
      gfx_fill(out, y0, 24, yy + 1, w1, 5, gfx_rgb(c, 0)); gfx_fill(out, y0, 24, yy + 1, w1, 1, gfx_rgb(lerp(c, 0xFFFFFF, 1, 2), 0)); gfx_fill(out, y0, 24, yy + 5, w1, 1, gfx_rgb(lerp(c, 0, 1, 3), 0));
    }
    gfx_text(out, y0, 23 + bw + 3, 1, pb, FACE_MID, gfx_rgb(pct_rgb(pn), 0));
  } else {
    char buf[8];
    dc_tlops_text(buf, D.tlops_shown);
    const int lx = gfx_text(out, y0, 2, 0, buf, FACE_BIG, gfx_rgb(alarm ? 0xFF4A4A : 0x35E07A, 0)) + 3;
    if (lx + 30 <= room + 3) {
      draw_text(out, y0, lx, 0, "TLOPS", g_ui[P_WHITE], 1, 0);
      const uint32_t load = D.frame * 2654435761u;
      for (int i = 0; i < 5; i++) {                           // activity lights under the label
        const int on = D.tlops_shown && ((load >> (i * 3)) & 7) > 1;
        gfx_fill(out, y0, lx + i * 6, 9, 5, 5, gfx_rgb(on ? (alarm ? 0xFFC83C : 0x35E07A) : 0x252D48, 0));
        if (on) gfx_fill(out, y0, lx + i * 6, 9, 5, 1, gfx_rgb(alarm ? 0xFFF0A0 : 0xB8FF8A, 0));
      }
    }
  }
}

static uint32_t s_hud_key;
static void hud_sign(void) {
  const int page = (int)((s_ms / 4000u) & 1u);
  uint32_t k = (uint32_t)page * 3u + (uint32_t)dc_alarm();
  k = k * 31u + (page ? D.pw_pct * 1009u + D.cl_pct : D.tlops_shown * 257u + D.frame);
  k = k * 31u + (uint32_t)D.live_temp10; k = k * 31u + (uint32_t)(D.live_wx1 | (D.live_flags << 8) | (D.net << 16) | (D.clock_approx << 20));
  if (k != s_hud_key) { s_hud_key = k; g_dirty |= 1u; }
}

static void band(uint16_t* out, int y0) {
  gfx_fill(out, y0, 0, y0, GC_W, 16, 0);
  int face = FACE_BIG, w = gfx_width(s_band, face);
  if (w > GC_W - 4) { face = FACE_MID; w = gfx_width(s_band, face); }
  gfx_text(out, y0, w > GC_W ? 0 : (GC_W - w) / 2, y0 + 1, s_band, face, s_band_red ? gfx_rgb(0xFF5A5A, 0) : 0xFFFF);
}

static void centred(uint16_t* out, int y0, int y, const char* s, uint32_t rgb, int face) {
  int w = gfx_width(s, face);
  if (face == FACE_BIG && w > 212) { face = FACE_MID; w = gfx_width(s, face); }
  gfx_text(out, y0, (GC_W - w) / 2, y, s, face, gfx_rgb(rgb, 0));
}

// Info card: the one number, big, and whether everything is green.
static void card(uint16_t* out, int y0) {
  const int alarm = dc_alarm();
  const uint32_t acc = alarm ? 0xFF4A4A : 0x2FF0D0;
  gfx_tex(out, y0, 0, y0, GC_W, 16, TX_CAP, 0, y0);
  gfx_dark(out, y0, 12, 32, 224, 184);
  gfx_fill(out, y0, 8, 28, 224, 184, gfx_rgb(acc, 0)); gfx_fill(out, y0, 10, 30, 220, 180, gfx_rgb(0x0E1226, 0)); gfx_fill(out, y0, 10, 30, 220, 24, gfx_rgb(0x1B2342, 0));
  char t[24];
  rom_cat(t, 0, DC_PS("GEEKQUEST AI"), 24);
  centred(out, y0, 34, t, 0xFFFFFF, FACE_BIG);
  dc_tlops_text(t, D.tlops_shown);
  centred(out, y0, 62, t, alarm ? 0xFF4A4A : 0x35E07A, FACE_HUGE);
  rom_cat(t, 0, DC_PS("TLOPS"), 24);
  centred(out, y0, 113, t, 0x9CB0DC, FACE_BIG);
  for (int k = 0; k < 2; k++) {
    const int p = k ? D.cl_pct : D.pw_pct, x = k ? 124 : 22;
    draw_text(out, y0, x, 138, k ? "COOLING" : "POWER", g_ui[P_WHITE], 1, 0);
    gfx_fill(out, y0, x, 148, 94, 8, gfx_rgb(0x39456A, 0)); gfx_fill(out, y0, x + 1, 149, (p > 100 ? 100 : p) * 92 / 100, 6, gfx_rgb(pct_rgb(p), 0));
  }
  rom_cat(t, 0, alarm == 1 ? DC_PS("WATER PLANT DOWN") : (alarm == 2 ? DC_PS("ROGUE ROBOT LOOSE") : DC_PS("ALL SYSTEMS GREEN")), 24);
  centred(out, y0, 166, t, alarm ? 0xFFC83C : 0xFFFFFF, FACE_BIG);
  if (g_clock_valid && D.year > 0) { dc_date_text(t, 24); centred(out, y0, 188, t, 0x9CB0DC, FACE_MID); }
}

// ------------------------------------------------------------------ the clock work and the public side
void dc_ui_init(void) {
  s_ms = 0; s_page_ms = 0; s_page = PG_STATUS;
  s_band[0] = 0; s_band_red = 0;
  D.card_ms = 0; D.card_acc = 0;
  s_scene_key = 0xFFFFFFFFu;
  band_update();
  gfx_scene();
  scene_sign();
}

void dc_ui_tick(uint32_t dt) {
  s_ms += dt;
  s_page_ms += dt;
  if (s_page_ms >= PAGE_MS) {
    s_page_ms = 0;
    for (int i = 0; i < PG_COUNT; i++) { s_page = (uint8_t)((s_page + 1) % PG_COUNT); if (page_ok(s_page)) break; }
  }
  band_update();
  if (D.card_ms) D.card_ms = (uint16_t)(D.card_ms > dt ? D.card_ms - dt : 0);
  else if (D.card_period) {
    D.card_acc += dt;
    if (D.card_acc >= (uint32_t)D.card_period * 60000u) {
      D.card_acc = 0;
      if (!dc_asleep() && !(D.night_quiet && dc_is_night())) dc_show_card();
    }
  }
  hud_sign();
  gfx_scene();
  scene_sign();
}

void dc_render(int s, uint16_t* out) {
  const int y0 = s * GC_STRIP_H;
  if (s == 0) { hud(out); return; }
  if (s == GC_ROWS - 1) { band(out, y0); return; }
  if (D.card_ms) { card(out, y0); return; }
  if (D.curtain) { gfx_fill(out, y0, 0, y0, GC_W, 16, 0); return; }
  ground(out, s);
  flats(out, y0);
  for (int i = 0; i < s_n; i++) {
    const Item* t = &s_it[i];
    if (t->id == S_CABLES) cables_row(out, y0, t->x);
    else if (s_top[i] < y0 + GC_STRIP_H && s_end[i] > y0) gfx_spr(out, y0, t->x, t->y, t->id, t->flip, t->pal == 255 ? -1 : t->pal);
  }
  if (outdoor() && dark_out()) {                               // lamps
    if (D.area == A_DOCK) { gfx_light(out, y0, 72, 52, 44, 26, 1); gfx_light(out, y0, 160, 58, 62, 34, 1); }
    else if (D.area == A_ROOF) { gfx_light(out, y0, 200, 200, 50, 34, 1); gfx_light(out, y0, 16, 56, 40, 28, 1); gfx_light(out, y0, 224, 56, 40, 28, 1); gfx_light(out, y0, 16, 190, 40, 28, 1); }
    else gfx_light(out, y0, 120, 120, 100, 70, 1);
  }
  const int kind = particles();
  if (kind) {
    const uint16_t c = gfx_rgb(kind == 1 ? 0xA8D8FF : 0xFFFFFF, 0);
    for (int i = 0; i < DROPS; i++) {
      const int x = s_drop[i][0], y = s_drop[i][1], h = kind == 1 ? 5 : 2;
      if (y >= y0 + GC_STRIP_H || y + h <= y0) continue;
      if (kind == 1) { gfx_fill(out, y0, x + 1, y, 1, h >> 1, c); gfx_fill(out, y0, x, y + (h >> 1), 1, h - (h >> 1), c); }
      else gfx_fill(out, y0, x, y, 2, h, c);
    }
  }
}
