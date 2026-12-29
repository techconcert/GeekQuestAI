// Instructions the clock's processor needs per picture: full redraws of each room, and the average and worst tick (game + what it redraws).
// -DBENCH_R7 measures the tree of r7, which had no gc_dirty_cols. See run.sh.
#include "gamecore.h"
#include "gq_types.h"
extern "C" void sim_write(const char*, int);
extern "C" void* memcpy(void*d,const void*s,unsigned n){char*a=(char*)d;const char*b=(const char*)s;while(n--)*a++=*b++;return d;}
extern "C" void* memset(void*d,int v,unsigned n){char*a=(char*)d;while(n--)*a++=(char)v;return d;}
extern "C" int memcmp(const void*d,const void*s,unsigned n){const unsigned char*a=(const unsigned char*)d,*b=(const unsigned char*)s;for(;n--;a++,b++)if(*a!=*b)return *a-*b;return 0;}
static inline uint32_t cc(){uint32_t v;asm volatile("rsr %0, ccount":"=a"(v));return v;}
static void num(const char*t,uint32_t v){static char b[80];int n=0;while(t[n]){b[n]=t[n];n++;}char q[12];int k=0;do q[k++]='0'+v%10;while(v/=10);while(k)b[n++]=q[--k];b[n++]='\n';sim_write(b,n);}
static uint16_t strip[240*16] __attribute__((aligned(4)));
static uint32_t s_px,s_runs,s_game;
static uint32_t frame(){uint32_t a=cc();for(int s=0;s<GC_ROWS;s++)gc_render_strip(s,strip);return cc()-a;}
static uint32_t step(){
  uint32_t a=cc();
  gc_tick(33);
  s_game+=cc()-a;
  const uint32_t mask=gc_dirty_mask();
  for(int s=0;s<GC_ROWS;s++){
    if(!((mask>>s)&1))continue;
#ifdef BENCH_R7
    gc_render_strip(s,strip);s_px+=3840;s_runs++;
#else
    uint32_t todo=gc_dirty_cols(s);          // as the drawing loop of firmware/main.cpp
    while(todo){
      int i=0;while(!((todo>>i)&1))i++;
      int e=i+1;while((todo>>e)&3)e++;
      if(!((todo>>(e-1))&1))e--;
      gc_render_part(s,strip,i*24,e*24);s_px+=(uint32_t)(e-i)*384;s_runs++;
      todo&=~(((1u<<(e-i))-1)<<i);
    }
#endif
  }
  gc_clear_dirty();
  return cc()-a;
}
static void ticks(const char*what,int n){
  sim_write(what,24);
  uint32_t sum=0,w=0;s_px=s_runs=s_game=0;
  for(int i=0;i<n;i++){uint32_t d=step();sum+=d;if(d>w)w=d;}
  num("  average tick ",sum/n);num("  worst tick   ",w);num("  of it game   ",s_game/n);num("  pixels/tick  ",s_px/n);num("  runs/10 ticks ",s_runs*10/n);
}
int main(){
  static const char*const ROOM[]={"hall ","network ","dock ","water ","farm ","office ","store "};
  gc_init(GC_SCENE_VILLAGE,7,1);gc_set_depth(40);gc_set_option(GC_OPT_CARD_PERIOD,0);gc_set_option(GC_OPT_SLEEP_MODE,1);
  gc_set_date(2026,11,16,1,0);gc_set_clock(12,0,1);gc_set_live_weather(GQ_W_CLEAR,215,0);
  gc_debug(GQ_DBG_ADD_RACKS,58);gc_debug(GQ_DBG_ADD_PANELS,28);gc_debug(GQ_DBG_ADD_TOWERS,6);gc_debug(GQ_DBG_ADD_CLEANERS,3);
  for(int i=0;i<30;i++)gc_tick(33);
  static const uint8_t VIA[7]={GQ_ACT_ROUNDS,GQ_ACT_INSPECT,0,GQ_ACT_INSPECT,GQ_ACT_INSPECT,GQ_ACT_COFFEE,GQ_ACT_SHOP};
  for(int a=0;a<GQ_AREA_MISSION;a++){
    if(!VIA[a])continue;
    gc_debug(GQ_DBG_FORCE_JOB,VIA[a]|((VIA[a]==GQ_ACT_INSPECT?a:0)<<8));
    for(int i=0;i<1500&&gc_query(GQ_Q_HERO_AREA)!=a;i++)gc_tick(33);
    for(int i=0;i<40;i++)gc_tick(33);
    sim_write("full redraw, ",13);num(gc_query(GQ_Q_HERO_AREA)==a?ROOM[a]:"not reached ",frame());
  }
  gc_debug(GQ_DBG_FORCE_JOB,GQ_ACT_ROUNDS);ticks("rounds, clear day       ",300);
  gc_debug(GQ_DBG_FORCE_JOB,GQ_ACT_INSPECT|(GQ_AREA_ROOF<<8));for(int i=0;i<300;i++)gc_tick(33);ticks("farm, clear day         ",300);
  gc_set_live_weather(GQ_W_RAIN,100,0);ticks("farm, rain              ",300);
  num("full redraw, rain ",frame());
}
