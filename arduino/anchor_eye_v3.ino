#include <EEPROM.h>
#include "GravityTDS.h"
#include <OneWire.h>
#include <DallasTemperature.h>
#include <Servo.h>


//#define TdsSensorPin A1
#define sensor_pin A2
#define ONE_WIRE_BUS 2

Servo servo;        ///RIGHT MOTOR
Servo servo1;       ///LEFT MOTOR
int motorRightA = 13;  
int motorRightB = 12;  
int bt=0;
int sped=1000;
bool semiauto=false;
const int voltageSensorPin=A4;
float vIn; 
float battery;                               
float vOut;
float voltageSensorVal;        
const float factor = 5.004;
const float vCC = 5.02;

//GravityTDS gravityTds;
OneWire oneWire(ONE_WIRE_BUS);
DallasTemperature tempSensor(&oneWire);


float temperature = 25, tdsValue = 0, calibration_value = 21.34;
int phval = 0, ntu;
unsigned long int avgval;
int buffer_arr[10], temp;
String dataLabel1 = "Temperature(C)";
//String dataLabel2 = "TDS(ppm)";
String dataLabel3 = "pH";
String dataLabel4 = "Turbidity(NTU)";
bool label = true, sample=false, fetch_battery=false, control_me=false;
int read_ADC;

const int trigPin[4]={9,8,5,4};
const int echoPin[4]={10,7,6,3};
// index: 0=back, 1=right, 2=left, 3=front
long duration[4]={0,0,0,0};
int distance[4]={0,0,0,0};

int tempo_semiauto=0;
void setup()
{
    Serial.begin(9600);
    for(int i=0;i<4;i++)
    {
      pinMode(trigPin[i],OUTPUT);
      pinMode(echoPin[i],INPUT);
    }
    //gravityTds.setPin(TdsSensorPin); 
    //gravityTds.begin();
    tempSensor.begin();
    pinMode(sensor_pin, INPUT);
    sample = false;
    fetch_battery=false;
    control_me=false;
    bt=0;
    sped=1000;
    semiauto=false;
    tempo_semiauto=0;
    servo.attach(motorRightA);
    servo1.attach(motorRightB);
    servo.writeMicroseconds(2000);
    servo1.writeMicroseconds(2000);
    delay(4000);
    servo.writeMicroseconds(1000);
    servo1.writeMicroseconds(1000);
    delay(1000);
}

void loop()
{
    if(Serial.available() > 0){
      String receivedData = Serial.readString();
      if(receivedData == "v"){
        fetch_battery=true;
      }
      else if(receivedData == "s"){
        sample = true;
      }
      else{
        int tix = receivedData.indexOf(':');
        int tempo_bt = (receivedData.substring(0,tix)).toInt();
        if(tempo_bt==7){
          semiauto = (receivedData.substring(tix+1,receivedData.length())).toInt();
        }
        else{
          bt = tempo_bt;
          sped = (receivedData.substring(tix+1,receivedData.length())).toInt();
        }
        control_me=true;
      }
    }
    digitalWrite(trigPin[0], LOW);
    digitalWrite(trigPin[1], LOW);
    digitalWrite(trigPin[2], LOW);
    digitalWrite(trigPin[3], LOW);
    delayMicroseconds(2);
    for(int i=0;i<4;i++)
    {
      digitalWrite(trigPin[i], HIGH);
      delayMicroseconds(10);
      digitalWrite(trigPin[i], LOW);
      duration[i] = pulseIn(echoPin[i], HIGH);
      distance[i] = duration[i] * 0.034 / 2;
      //Serial.print(distance[i]);
      //Serial.print("  ");
    }
    //Serial.println();
   
    
    if(bt==0){                              //STOP
      servo.writeMicroseconds(1000);
      servo1.writeMicroseconds(1000);
      //delay(2000);
    }
    else if(bt==1){                         //FORWARD
      if(semiauto && distance[3]<10){
        servo.writeMicroseconds(1000);
        servo1.writeMicroseconds(1000);
      }
      else{
        servo.writeMicroseconds(sped);
        servo1.writeMicroseconds(sped);
      }
    }
    else if(bt==2){                         //LEFT
      if(semiauto && distance[2]<10){
        servo.writeMicroseconds(1000);
        servo1.writeMicroseconds(1000);
      }
      else{
        if(sped<1200)
        {
          servo.writeMicroseconds(sped);
          servo1.writeMicroseconds(1000);
        }
        else if(sped>=1200 && sped <1400)
        {
          servo.writeMicroseconds(sped);
          servo1.writeMicroseconds(1000);
        }
        else if(sped>=1400 && sped <1600)
        {
          servo.writeMicroseconds(sped);
          servo1.writeMicroseconds(1000);
        }
        else if(sped>=1600 && sped <=2000)
        {
          servo.writeMicroseconds(sped);
          servo1.writeMicroseconds(1000);
        }
      }
    }
    else if(bt==3){                         //RIGHT
      if(semiauto && distance[1]<10){
        servo.writeMicroseconds(1000);
        servo1.writeMicroseconds(1000);
      }
      else{
        if(sped<1200)
        {
          servo1.writeMicroseconds(sped);
          servo.writeMicroseconds(1000);
        }
        else if(sped>=1200 && sped <1400)
        {
          servo1.writeMicroseconds(sped);
          servo.writeMicroseconds(1000);
        }
        else if(sped>=1400 && sped <1600)
        {
          servo1.writeMicroseconds(sped);
          servo.writeMicroseconds(1000);
        }
        else if(sped>=1600 && sped <=2000)
        {
          servo1.writeMicroseconds(sped);
          servo.writeMicroseconds(1000);
        }
      }
    }
    else if(bt==4){                         //STOP
      servo.writeMicroseconds(1000);
      servo1.writeMicroseconds(1000);
      //delay(4000);
    }
    if(fetch_battery){                                 // Fetch Battery Percentage
      voltageSensorVal = analogRead(voltageSensorPin);  //Voltage Start
      vOut = (voltageSensorVal / 1024) * vCC;
      vIn =  vOut * factor;
      vIn=vIn-10.5;
      if(vIn<0) vIn=0;
      battery=(vIn/2.25);  //Voltage End
      //battery=map(battery,0,1,10.5,12.75);
      
      fetch_battery=false;
      Serial.println(String(battery));
    }
    if(sample){     //                        //TAKE SAMPLES W SENSORS AND SEND TO PI
      
      tempSensor.requestTemperatures();
      temperature = tempSensor.getTempCByIndex(0);
      //gravityTds.update();
      //tdsValue = gravityTds.getTdsValue();
  
      read_ADC = analogRead(sensor_pin);
      if (read_ADC > 208)
          read_ADC = 208;
      ntu = map(read_ADC, 0, 208, 300, 0);
  
      for (int i = 0; i < 10; i++)
      {
          buffer_arr[i] = analogRead(A0);
          delay(30);
      }
  
      for (int i = 0; i < 9; i++)
      {
          for (int j = i + 1; j < 10; j++)
          {
              if (buffer_arr[i] > buffer_arr[j])
              {
                  temp = buffer_arr[i];
                  buffer_arr[i] = buffer_arr[j];
                  buffer_arr[j] = temp;
              }
          }
      }
  
      avgval = 0;
  
      for (int i = 2; i < 8; i++)
      {
          avgval += buffer_arr[i];
      }
  
      float volt = (float)avgval * 5.0 / 1024 / 6;
      float ph_act = -4.70 * volt + calibration_value;
      ph_act = max(ph_act, 1.0);
      ph_act = min(ph_act, 13.0);
  
      sample = false;
      Serial.println("temp:"+String(temperature)+":ph:"+String(ph_act)+":turb:"+String(ntu));
    }
    if(control_me){
      control_me=false;
      Serial.println("response");
    }
}
