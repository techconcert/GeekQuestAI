// Drawing primitives of the game (r8). Integer maths only, no heap. Art: gfx_art.h, made by art/gen.py.
// Flash is read in aligned 32 bit words: 8 pixels at once, and clear words are skipped.
#include "gfx.h"

#if defined(__GNUC__) && !defined(__clang__)
#pragma GCC optimize("O2")
#endif

uint16_t g_gp[GFX_PALS][16];
int g_cx0 = 0, g_cx1 = GC_W;

static inline uint16_t dim(uint16_t c) { return (uint16_t)(((c >> 1) & 0x7BEF) + ((c >> 3) & 0x18E3)); }      // 5/8

void gfx_palettes(void) {
  for (int p = 0; p < GFX_PALS; p++) {
    int glow = GC_RD16(&GFX_GLOW[p]);
    for (int i = 0; i < 16; i++) g_gp[p][i] = make_colour(GC_RD16(&GFX_PAL[p * 16 + i]), !((glow >> i) & 1));
  }
}

uint16_t gfx_rgb(uint32_t c, int tinted) {
  return make_colour((uint16_t)(((c >> 8) & 0xF800) | ((c >> 5) & 0x07E0) | ((c >> 3) & 0x001F)), tinted);
}

void gfx_tex(uint16_t* out, int y0, int x, int y, int w, int h, int tex, int u, int v) {
  uint32_t t = GC_RD32((const uint32_t*)&GFX_TEXTURES[tex]);
  const int mask = (t >> 16) & 255, wpr = (mask + 1) >> 3;
  const uint32_t* base = &GFX_TEX[t & 0xFFFF];
  const uint16_t* pal = g_gp[t >> 24];
  const int xs = x;
  int x1 = x + w, r0 = y > y0 ? y : y0, r1 = y + h < y0 + GC_STRIP_H ? y + h : y0 + GC_STRIP_H;
  if (x < g_cx0) x = g_cx0;
  if (x1 > g_cx1) x1 = g_cx1;
  if (x >= x1) return;
  for (int r = r0; r < r1; r++) {
    const uint32_t* row = base + ((r - y + v) & mask) * wpr;
    uint16_t* d = out + (r - y0) * GC_W + x;
    int k = (x - xs + u) & mask, n = x1 - x;
    while (n > 0) {
      uint32_t q = GC_RD32(row + (k >> 3)) >> ((k & 7) * 4);
      int m = 8 - (k & 7);
      if (m > n) m = n;
      k = (k + m) & mask; n -= m;
      if (m == 8) {
        d[0] = pal[q & 15]; d[1] = pal[(q >> 4) & 15]; d[2] = pal[(q >> 8) & 15]; d[3] = pal[(q >> 12) & 15];
        d[4] = pal[(q >> 16) & 15]; d[5] = pal[(q >> 20) & 15]; d[6] = pal[(q >> 24) & 15]; d[7] = pal[q >> 28];
        d += 8;
      } else
        for (; m > 0; m--, q >>= 4) *d++ = pal[q & 15];
    }
  }
}

struct SprHead { int w, h, ox, oy, at, pal; };
static inline void head(int id, SprHead* s) {
  const uint32_t* p = (const uint32_t*)&GFX_SPR[id];
  uint32_t a = GC_RD32(p), b = GC_RD32(p + 1);
  s->w = a & 255; s->h = (a >> 8) & 255; s->ox = (int8_t)(a >> 16); s->oy = (int8_t)(a >> 24); s->at = b & 0xFFFF; s->pal = (b >> 16) & 255;
}

void gfx_box(int id, int x, int y, int flip, int* b) {
  SprHead s;
  head(id, &s);
  b[0] = x + (flip ? 16 - s.ox - s.w * 8 : s.ox); b[1] = y + s.oy; b[2] = b[0] + s.w * 8; b[3] = b[1] + s.h;
}

void gfx_spr(uint16_t* out, int y0, int x, int y, int id, int flip, int palno) {
  SprHead s;
  head(id, &s);
  y += s.oy;
  if (y >= y0 + GC_STRIP_H || y + s.h <= y0) return;
  x += flip ? 16 - s.ox - s.w * 8 : s.ox;
  if (x >= g_cx1 || x + s.w * 8 <= g_cx0) return;
  const uint16_t* pal = g_gp[palno < 0 ? s.pal : palno];
  int r0 = y0 > y ? y0 - y : 0, r1 = y0 + GC_STRIP_H - y < s.h ? y0 + GC_STRIP_H - y : s.h;
  for (int r = r0; r < r1; r++) {
    const uint32_t* p = &GFX_DATA[GC_RD16(&GFX_ROW[s.at + r])];
    uint16_t* line = out + (y + r - y0) * GC_W;
    for (int i = 0; i < s.w; i++) {
      int px = x + (flip ? s.w - 1 - i : i) * 8;
      if (px + 8 <= g_cx0 || px >= g_cx1) continue;
      uint32_t q = GC_RD32(p + i);
      if (!q) continue;
      if (flip) {                                          // the eight pixels the other way round
        q = (q >> 16) | (q << 16); q = ((q >> 8) & 0x00FF00FFu) | ((q & 0x00FF00FFu) << 8); q = ((q >> 4) & 0x0F0F0F0Fu) | ((q & 0x0F0F0F0Fu) << 4);
      }
      if (px < g_cx0) { q >>= (g_cx0 - px) * 4; px = g_cx0; }
      uint16_t* d = line + px;
      if (px + 8 > g_cx1) q &= (1u << ((g_cx1 - px) * 4)) - 1;      // px < g_cx1: the shift is 4..28
      for (; q; q >>= 4, d++) {
        int c = q & 15;
        if (!c) continue;
        *d = c == 15 ? dim(*d) : pal[c];
      }
    }
  }
}

void gfx_fill(uint16_t* out, int y0, int x, int y, int w, int h, uint16_t c) {
  int x1 = x + w < g_cx1 ? x + w : g_cx1, r0 = y > y0 ? y : y0, r1 = y + h < y0 + GC_STRIP_H ? y + h : y0 + GC_STRIP_H;
  if (x < g_cx0) x = g_cx0;
  for (int r = r0; r < r1; r++) { uint16_t* d = out + (r - y0) * GC_W; for (int i = x; i < x1; i++) d[i] = c; }
}

void gfx_dark(uint16_t* out, int y0, int x, int y, int w, int h) {
  int x1 = x + w < g_cx1 ? x + w : g_cx1, r0 = y > y0 ? y : y0, r1 = y + h < y0 + GC_STRIP_H ? y + h : y0 + GC_STRIP_H;
  if (x < g_cx0) x = g_cx0;
  for (int r = r0; r < r1; r++) { uint16_t* d = out + (r - y0) * GC_W; for (int i = x; i < x1; i++) d[i] = dim(d[i]); }
}

void gfx_light(uint16_t* out, int y0, int cx, int cy, int rx, int ry, int warm) {
  if (cy + ry <= y0 || cy - ry >= y0 + GC_STRIP_H) return;
  int xa = cx - rx > g_cx0 ? cx - rx : g_cx0, xb = cx + rx < g_cx1 ? cx + rx : g_cx1;
  const int kx = 65536 / (rx * rx), ky = 65536 / (ry * ry);
  for (int r = 0; r < GC_STRIP_H; r++) {
    int dy = y0 + r - cy, e = dy * dy * ky;
    if (e >= 65536) continue;
    uint16_t* d = out + r * GC_W;
    for (int x = xa; x < xb; x++) {
      int f = 65536 - e - (x - cx) * (x - cx) * kx;
      if (f <= 0) continue;
      f = (f * 10 + (((x ^ (y0 + r)) & 1) << 15)) >> 16;      // 0..10, a light dither
      int c = d[x], R = (c >> 11) + f, G = ((c >> 5) & 63) + (warm ? f + (f >> 1) : f * 2), B = (c & 31) + (warm ? f >> 2 : f);
      d[x] = (uint16_t)(((R > 31 ? 31 : R) << 11) | ((G > 63 ? 63 : G) << 5) | (B > 31 ? 31 : B));
    }
  }
}

// ------------------------------------------------------------------ letters: 4 greys, digits of one width
static int text(uint16_t* out, int y0, int x, int y, const char* s, int face, uint16_t col) {
  const uint8_t* bits = face == FACE_BIG ? GFX_FBIG : (face == FACE_MID ? GFX_FMID : GFX_FHUGE);
  const uint16_t* meta = face == FACE_BIG ? GFX_FBIG_M : (face == FACE_MID ? GFX_FMID_M : GFX_FHUGE_M);
  const char* set = face == FACE_HUGE ? GFX_FHUGE_C : GFX_FBIG_C;
  const int h = face == FACE_HUGE ? 48 : 16;
  uint16_t shade[4] = {0, (uint16_t)((col >> 2) & 0x39E7), dim(col), col};
  for (; *s; s++) {
    char ch = *s;
    if (ch >= 'a' && ch <= 'z') ch = (char)(ch - 32);
    int g = 0;
    while (set[g] && set[g] != ch) g++;
    if (!set[g]) { if (face == FACE_HUGE) continue; g = str_len(set) - 1; }      // unknown: a space
    int w = GC_RD16(&meta[g * 2]), off = GC_RD16(&meta[g * 2 + 1]), bw = (w + 3) >> 2;
    if (out && x < g_cx1 && x + w > g_cx0)
      for (int r = 0; r < h; r++) {
        int ry = y + r - y0;
        if (ry < 0 || ry >= GC_STRIP_H) continue;
        uint16_t* d = out + ry * GC_W + x;
        for (int c = 0; c < w; c++) {
          int v = (GC_RD8(&bits[off + r * bw + (c >> 2)]) >> (6 - (c & 3) * 2)) & 3;
          if (v && x + c >= g_cx0 && x + c < g_cx1) d[c] = shade[v];
        }
      }
    x += w;
  }
  return x;
}
int gfx_width(const char* s, int face) { return text(0, 0, 0, 0, s, face, 0); }
int gfx_text(uint16_t* out, int y0, int x, int y, const char* s, int face, uint16_t c) { return text(out, y0, x, y, s, face, c); }
