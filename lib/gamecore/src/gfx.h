// Drawing primitives of the game (r8): textures, sprites, letters, light. One 240x16 strip at a time, inside a range of columns.
#pragma once
#include "gc_internal.h"
#include "gfx_art.h"

enum { GFX_BLK = 24, GFX_BLKS = GC_W / GFX_BLK };      // a strip is 10 blocks of 24 columns: the unit that is redrawn
enum { FACE_BIG, FACE_MID, FACE_HUGE };                // 14, 11 and 44 px capitals

extern uint16_t g_gp[GFX_PALS][16];                    // every palette, ready to use: tinted (except the colours that glow) and with the colour depth
extern int g_cx0, g_cx1;                               // the columns that are drawn

void gfx_palettes(void);                               // after a change of tint or colour depth
uint16_t gfx_rgb(uint32_t rgb, int tinted);            // 0xRRGGBB -> a colour of the screen
void gfx_tex(uint16_t* out, int y0, int x, int y, int w, int h, int tex, int u, int v);      // the texture's pixel (u, v) lies at the top left of the screen
void gfx_spr(uint16_t* out, int y0, int x, int y, int id, int flip, int pal = -1);           // x, y: top left of the tile it stands on
void gfx_box(int id, int x, int y, int flip, int* b);  // the pixels it covers: b = x0, y0, x1, y1 (exclusive)
void gfx_fill(uint16_t* out, int y0, int x, int y, int w, int h, uint16_t c);
void gfx_dark(uint16_t* out, int y0, int x, int y, int w, int h);        // ground shadow
void gfx_light(uint16_t* out, int y0, int cx, int cy, int rx, int ry, int warm);      // a pool of light
int  gfx_width(const char* s, int face);
int  gfx_text(uint16_t* out, int y0, int x, int y, const char* s, int face, uint16_t c);     // returns the x behind the text
