#ifndef PPX_UI_H
#define PPX_UI_H
#include <stdint.h>
#include <stdbool.h>
#include <stddef.h>
#define PPX_UI_N 120
typedef enum {PPX_SCOPE,PPX_METER,PPX_LOGIC,PPX_STATUS,PPX_PAGE_COUNT} ppx_page;
typedef struct {ppx_page page; bool have, hold; uint32_t last_ms, seq; uint8_t valid; int32_t uv,ua; uint32_t rate; int16_t a[PPX_UI_N],b[PPX_UI_N]; uint8_t logic[PPX_UI_N]; size_t samples;} ppx_ui;
typedef struct {void *ctx; void (*rect)(void*,int,int,int,int,uint16_t); void (*text)(void*,int,int,const char*,uint16_t); void (*line)(void*,int,int,int,int,uint16_t);} ppx_draw;
void ppx_ui_init(ppx_ui *u);
bool ppx_ui_receive(ppx_ui *u,const uint8_t *frame,size_t len,uint32_t now);
void ppx_ui_key(ppx_ui *u,int key);
void ppx_ui_draw(const ppx_ui *u,const ppx_draw *d,uint32_t now);
#endif
