#include "../../ppx_ui.h"
#include "../../ppx_core.h"
#include <stdio.h>
#include <string.h>
#define WHITE 0xffffu
#define BG 0x10a3u
#define GRID 0x31c7u
#define CYAN 0x07ffu
#define YELLOW 0xffe0u
#define RED 0xf986u
static uint32_t le32(const uint8_t *p){return (uint32_t)p[0]|(uint32_t)p[1]<<8|(uint32_t)p[2]<<16|(uint32_t)p[3]<<24;}
static int16_t le16s(const uint8_t *p){uint32_t v=(uint32_t)p[0]|(uint32_t)p[1]<<8;return (int16_t)(v<32768u?(int32_t)v:(int32_t)v-65536);}
static int32_t le32s(const uint8_t *p){uint32_t v=le32(p);return v<=INT32_MAX?(int32_t)v:-1-(int32_t)(UINT32_MAX-v);}
void ppx_ui_init(ppx_ui *u){memset(u,0,sizeof(*u));}
bool ppx_ui_receive(ppx_ui *u,const uint8_t *frame,size_t len,uint32_t now){
 uint8_t type;uint32_t seq,us;const uint8_t *p;uint16_t n;
 if(!ppx_unpack(frame,len,&type,&seq,&us,&p,&n)||type!=6||n!=13+5*PPX_UI_N||p[0]>7)return false;
 if(u->have && (uint32_t)(now-u->last_ms)<2000u){uint32_t delta=seq-u->seq;if(!delta||delta>=0x80000000u)return false;}
 if(u->hold)return true;
 uint32_t rate=le32(p+9);if((p[0]&6u)&&rate==0)return false;
 u->valid=p[0];u->uv=le32s(p+1);u->ua=le32s(p+5);u->rate=rate;
 for(size_t i=0;i<PPX_UI_N;i++){u->a[i]=le16s(p+13+5*i);u->b[i]=le16s(p+15+5*i);u->logic[i]=p[17+5*i];}
 u->samples=PPX_UI_N;u->last_ms=now;u->seq=seq;u->have=true;return true;
}
void ppx_ui_key(ppx_ui *u,int key){
 if(key==1)u->page=(ppx_page)((u->page+1)%PPX_PAGE_COUNT);
 if(key==-1)u->page=(ppx_page)((u->page+PPX_PAGE_COUNT-1)%PPX_PAGE_COUNT);
 if(key==2&&u->have)u->hold=!u->hold;
 if(key==0){u->hold=false;u->page=PPX_SCOPE;}
}
static int y(int16_t mv,int full){int v=186-(int)mv*132/full;return v<54?54:v>186?186:v;}
void ppx_ui_draw(const ppx_ui *u,const ppx_draw *d,uint32_t now){
 static const char *pages[]={"SCOPE","METER","LOGIC","SYSTEM"};
 char b[64];bool fresh=u->have&&(u->hold||(uint32_t)(now-u->last_ms)<2000u);
 d->rect(d->ctx,0,0,240,240,BG);d->text(d->ctx,9,8,"POCKETPROBE X",CYAN);d->text(d->ctx,9,27,pages[u->page],WHITE);
 d->text(d->ctx,160,27,u->hold?"HOLD":fresh?"LIVE":"OFFLINE",fresh?YELLOW:RED);
 d->line(d->ctx,8,46,232,46,GRID);
 if(!fresh){d->text(d->ctx,12,100,"NO VALID DATA",RED);d->text(d->ctx,12,120,"Check acquisition link",WHITE);}
 else if(u->page==PPX_SCOPE&&(u->valid&2u)){
  int full=5000;for(size_t i=0;i<u->samples;i++){int v=u->a[i]>u->b[i]?u->a[i]:u->b[i];if(v>full)full=v>24000?32000:v>10000?24000:10000;}
  for(int i=0;i<5;i++){d->line(d->ctx,8,54+33*i,230,54+33*i,GRID);d->line(d->ctx,8+55*i,54,8+55*i,186,GRID);}
  for(size_t i=1;i<u->samples;i++){int x1=8+(int)(222*(i-1)/(PPX_UI_N-1)),x2=8+(int)(222*i/(PPX_UI_N-1));d->line(d->ctx,x1,y(u->a[i-1],full),x2,y(u->a[i],full),CYAN);d->line(d->ctx,x1,y(u->b[i-1],full),x2,y(u->b[i],full),YELLOW);}
  snprintf(b,sizeof(b),"%lu Sa/s | 0-%d V",(unsigned long)u->rate,full/1000);d->text(d->ctx,8,195,b,WHITE);
 }else if(u->page==PPX_METER&&(u->valid&1u)){
  snprintf(b,sizeof(b),"V  %.4f V",u->uv/1000000.0);d->text(d->ctx,12,75,b,CYAN);
  snprintf(b,sizeof(b),"I  %.3f mA",u->ua/1000.0);d->text(d->ctx,12,105,b,YELLOW);
  snprintf(b,sizeof(b),"P  %.4f W",(double)u->uv*u->ua/1e12);d->text(d->ctx,12,135,b,WHITE);
 }else if(u->page==PPX_LOGIC&&(u->valid&4u)){
  for(int ch=0;ch<8;ch++){int yy=66+16*ch;snprintf(b,sizeof(b),"D%d",ch);d->text(d->ctx,4,yy-6,b,WHITE);for(size_t i=1;i<u->samples;i++){int x1=25+(int)(202*(i-1)/(PPX_UI_N-1)),x2=25+(int)(202*i/(PPX_UI_N-1));int v1=yy-9*((u->logic[i-1]>>ch)&1),v2=yy-9*((u->logic[i]>>ch)&1);d->line(d->ctx,x1,v1,x2,v1,CYAN);d->line(d->ctx,x2,v1,x2,v2,CYAN);}}
 }else if(u->page==PPX_STATUS){snprintf(b,sizeof(b),"Frame %lu",(unsigned long)u->seq);d->text(d->ctx,12,76,b,WHITE);d->text(d->ctx,12,100,"Outputs: not controlled",YELLOW);}
 else d->text(d->ctx,12,100,"MODE DATA UNAVAILABLE",RED);
 d->line(d->ctx,8,216,232,216,GRID);d->text(d->ctx,8,223,"UP/DOWN  OK:HOLD  BACK",WHITE);
}
