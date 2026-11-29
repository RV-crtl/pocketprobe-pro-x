#include <Arduino.h>
#include <SPI.h>
#include <Adafruit_GFX.h>
#include <Adafruit_ST7789.h>
#include "driver/spi_slave.h"
#include "driver/gpio.h"
#include "esp_attr.h"
extern "C" {
#include "../../ppx_ui.h"
}
static SPIClass lcdSPI(HSPI);
static Adafruit_ST7789 lcd(&lcdSPI,9,15,16);
static GFXcanvas16 canvas(240,240);
static ppx_ui ui;
static DMA_ATTR uint8_t rx[636] __attribute__((aligned(4)));
static spi_slave_transaction_t txn;
static bool queued=false;
static bool link_ok=false;
static void IRAM_ATTR started(spi_slave_transaction_t*){gpio_set_level(GPIO_NUM_14,1);}
static void IRAM_ATTR ended(spi_slave_transaction_t*){gpio_set_level(GPIO_NUM_14,0);}
static void out(int p,int v){digitalWrite(p,v);pinMode(p,OUTPUT);}
static void rect(void*,int x,int y,int w,int h,uint16_t c){canvas.fillRect(x,y,w,h,c);}
static void text(void*,int x,int y,const char*s,uint16_t c){canvas.setCursor(x,y);canvas.setTextColor(c);canvas.setTextSize(1);canvas.print(s);}
static void line(void*,int x,int y,int a,int b,uint16_t c){canvas.drawLine(x,y,a,b,c);}
static const ppx_draw draw={nullptr,rect,text,line};
struct Key{int pin,code;bool raw,stable;uint32_t changed;};
static Key keys[]={{38,1,true,true,0},{2,-1,true,true,0},{21,2,true,true,0},{18,0,true,true,0}};
void setup(){
 out(42,LOW);out(41,LOW);out(7,HIGH);out(8,HIGH);out(9,HIGH);out(14,LOW);out(17,LOW);
 for(auto &k:keys)pinMode(k.pin,INPUT_PULLUP);
 ppx_ui_init(&ui);
 lcdSPI.begin(4,6,5,9);lcd.init(240,240);lcd.setRotation(0);
 // Use only with a module whose BL is a logic enable, not a bare LED load.
 digitalWrite(17,HIGH);
 spi_bus_config_t bus={};bus.mosi_io_num=11;bus.miso_io_num=13;bus.sclk_io_num=12;bus.quadwp_io_num=-1;bus.quadhd_io_num=-1;bus.max_transfer_sz=sizeof(rx);
 spi_slave_interface_config_t cfg={};cfg.spics_io_num=10;cfg.queue_size=1;cfg.mode=0;cfg.post_setup_cb=started;cfg.post_trans_cb=ended;
 link_ok=(spi_slave_initialize(SPI2_HOST,&bus,&cfg,SPI_DMA_CH_AUTO)==ESP_OK);
}
void loop(){
 if(link_ok&&!queued){memset(&txn,0,sizeof(txn));txn.length=sizeof(rx)*8;txn.rx_buffer=rx;queued=spi_slave_queue_trans(SPI2_HOST,&txn,0)==ESP_OK;}
 if(queued){spi_slave_transaction_t *done=nullptr;if(spi_slave_get_trans_result(SPI2_HOST,&done,0)==ESP_OK){
   queued=false;if(done->trans_len==sizeof(rx)*8)ppx_ui_receive(&ui,rx,633,millis());
 }}
 uint32_t now=millis();
 for(auto &k:keys){bool r=digitalRead(k.pin);if(r!=k.raw){k.raw=r;k.changed=now;}if(r!=k.stable&&(uint32_t)(now-k.changed)>=25){k.stable=r;if(!r)ppx_ui_key(&ui,k.code);}}
 static uint32_t last=0;
 if((uint32_t)(now-last)>=200){last=now;ppx_ui_draw(&ui,&draw,now);canvas.setCursor(9,35); // header retains page title
 canvas.fillRect(8,207,224,8,0x10a3);canvas.setCursor(8,207);canvas.setTextColor(0xffe0);canvas.print("UNCALIBRATED - prototype");
 lcd.drawRGBBitmap(0,0,canvas.getBuffer(),240,240);}
 delay(1);
}
