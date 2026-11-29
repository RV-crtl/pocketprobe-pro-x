#include <Arduino.h>
#include <SPI.h>
#include <Wire.h>
extern "C" {
#include "../../ppx_core.h"
}
static SPIClass link(PA7,PA6,PA5);
static uint8_t payload[613],frame[636];
static uint32_t sequence;
static void out(uint32_t p,uint8_t value){digitalWrite(p,value);pinMode(p,OUTPUT);}
static void le(uint8_t *p,uint32_t x,int n){for(int i=0;i<n;i++)p[i]=uint8_t(x>>(8*i));}
static bool regread(uint8_t r,uint16_t &val){
 Wire.beginTransmission(0x40);Wire.write(r);
 if(Wire.endTransmission(false)!=0)return false;
 if(Wire.requestFrom((uint8_t)0x40,(uint8_t)2)!=2)return false;
 val=uint16_t(Wire.read())<<8;val|=uint8_t(Wire.read());return true;
}
static uint16_t mv(uint32_t p){return uint16_t(analogRead(p)*3300.0*PPX_DIV/4095.0+0.5);}
void setup(){
 out(PC10,HIGH);out(PB9,HIGH);out(PB1,LOW);out(PB2,LOW);out(PB15,LOW);out(PB14,HIGH);out(PA4,LOW);out(PA8,LOW);
 out(PA15,HIGH);pinMode(PD2,INPUT_PULLDOWN);
 const uint32_t logicPins[]={PC0,PC1,PC2,PC3,PC4,PC5,PC6,PC7};for(uint32_t p:logicPins)pinMode(p,INPUT);
 analogReadResolution(12);
 Wire.setSDA(PB7);Wire.setSCL(PB6);Wire.begin();Wire.setClock(100000);
 link.begin();
}
void loop(){
 uint32_t start=micros();
 for(unsigned i=0;i<120;i++){
  while((uint32_t)(micros()-start)<1000*i){}
  uint8_t *p=payload+13+5*i;
  le(p,mv(PA0),2);le(p+2,mv(PA1),2);p[4]=uint8_t(GPIOC->IDR);
 }
 uint32_t elapsed=micros()-start;
 uint16_t v=0,i=0;bool meter=regread(2,v)&&regread(1,i);
 payload[0]=uint8_t(6|(meter?1:0));
 le(payload+1,meter?uint32_t(v)*1250u:0,4);le(payload+5,meter?uint32_t(int32_t(int16_t(i))*50):0,4);
 le(payload+9,elapsed?119000000u/elapsed:0,4);
 if(!digitalRead(PD2))return;
 // A 120-ms acquisition gap guarantees the receiver can requeue. CS is always inactive otherwise.
 memset(frame,0,sizeof(frame));size_t n=ppx_pack(frame,sizeof(frame),6,++sequence,start,payload,sizeof(payload));
 if(n!=633)return;
 link.beginTransaction(SPISettings(1000000,MSBFIRST,SPI_MODE0));digitalWrite(PA15,LOW);
 for(size_t j=0;j<sizeof(frame);j++)link.transfer(frame[j]);
 digitalWrite(PA15,HIGH);link.endTransaction();
}
