#include "ppx_ui.h"
#include "ppx_core.h"
#include <assert.h>
#include <string.h>
#include <stdio.h>
static unsigned calls;static bool offline;
static void rect(void *c,int x,int y,int w,int h,uint16_t k){(void)c;(void)x;(void)y;(void)w;(void)h;(void)k;calls++;}
static void line(void *c,int x,int y,int x2,int y2,uint16_t k){rect(c,x,y,x2,y2,k);}
static void txt(void *c,int x,int y,const char *s,uint16_t k){rect(c,x,y,0,0,k);if(!strcmp(s,"NO VALID DATA"))offline=true;}
int main(void){ppx_ui u;ppx_ui_init(&u);ppx_draw d={0,rect,txt,line};ppx_ui_draw(&u,&d,0);assert(offline);
 uint8_t p[613]={7},f[700];p[9]=1;size_t n=ppx_pack(f,sizeof(f),6,1,0,p,sizeof(p));assert(n);assert(ppx_ui_receive(&u,f,n,100));assert(u.have&&u.rate==1&&u.samples==120);assert(!ppx_ui_receive(&u,f,n,101));f[n-1]^=1;assert(!ppx_ui_receive(&u,f,n,102));f[n-1]^=1;
 calls=0;offline=false;ppx_ui_draw(&u,&d,200);assert(calls>200&&!offline);
 ppx_ui_key(&u,1);assert(u.page==PPX_METER);ppx_ui_key(&u,2);assert(u.hold);offline=false;ppx_ui_draw(&u,&d,5000);assert(!offline);ppx_ui_key(&u,2);ppx_ui_draw(&u,&d,5000);assert(offline);ppx_ui_key(&u,0);assert(u.page==PPX_SCOPE);
 n=ppx_pack(f,sizeof(f),6,0,0,p,sizeof(p));assert(ppx_ui_receive(&u,f,n,5001));puts("PPX UI host tests PASS");return 0;}
