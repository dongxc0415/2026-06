/**
 * 智能植物养护系统 — STM32F103C8T6 固件
 *
 * 引脚接线:
 *   PA0  → DHT11 数据脚
 *   PA1  → 土壤湿度传感器 AO (模拟输出)
 *   PA2  → 光敏传感器 AO (模拟输出)
 *   PB0  → 继电器 IN (低电平触发)
 *   PA9  → USB-TXD (串口1发送)
 *   PA10 → USB-RXD (串口1接收)
 *
 * 注意: DHT11 和继电器模块都需要 3.3V/5V 供电，不是从 GPIO 取电
 */

#include <Arduino.h>
#include <DHT.h>
#include <ArduinoJson.h>

// ==================== 引脚定义 ====================
#define PIN_DHT11         PA0
#define PIN_SOIL_MOISTURE PA1
#define PIN_LIGHT         PA2
#define PIN_RELAY         PB0

#define DHT_TYPE          DHT11

// ==================== 全局对象 ====================
DHT dht(PIN_DHT11, DHT_TYPE);
HardwareSerial &pcSerial = Serial1;  // USART1: PA9/PA10, 通过 USB-TTL 连接 PC

// ==================== 初始化 ====================
void setup() {
  pinMode(PIN_SOIL_MOISTURE, INPUT_ANALOG);
  pinMode(PIN_LIGHT,         INPUT_ANALOG);
  pinMode(PIN_RELAY,         OUTPUT);
  digitalWrite(PIN_RELAY, HIGH);  // 继电器低电平触发，HIGH=关闭

  dht.begin();
  pcSerial.begin(115200);

  // 等待串口稳定
  delay(1000);
}

// ==================== 主循环 ====================
void loop() {
  if (pcSerial.available() > 0) {
    String raw = pcSerial.readStringUntil('\n');
    raw.trim();
    if (raw.length() == 0) return;

    JsonDocument doc;
    DeserializationError err = deserializeJson(doc, raw);
    if (err) {
      sendError("JSON 解析失败: " + String(err.c_str()));
      return;
    }

    String cmd = doc["cmd"].as<String>();
    if (cmd == "read_sensors") {
      handleReadSensors();
    } else if (cmd == "pump_on") {
      int duration = doc["duration"] | 5;
      handlePumpOn(duration);
    } else if (cmd == "pump_off") {
      handlePumpOff();
    } else {
      sendError("未知指令: " + cmd);
    }
  }
}

// ==================== 指令处理 ====================

void handleReadSensors() {
  float humidity = dht.readHumidity();
  float temperature = dht.readTemperature();

  if (isnan(humidity) || isnan(temperature)) {
    sendError("DHT11 传感器读取失败，请检查接线");
    return;
  }

  int soilRaw = analogRead(PIN_SOIL_MOISTURE);
  int lightRaw = analogRead(PIN_LIGHT);

  // 模拟值映射到 0-100%
  // STM32 ADC 12位: 0-4095
  int soilMoisture = map(soilRaw, 0, 4095, 100, 0);  // 土壤湿度: AO越高湿度越低
  int light = map(lightRaw, 0, 4095, 0, 100);        // 光照强度

  // 边界约束
  soilMoisture = constrain(soilMoisture, 0, 100);
  light = constrain(light, 0, 100);

  JsonDocument resp;
  resp["status"] = "ok";
  JsonObject data = resp["data"].to<JsonObject>();
  data["soil_moisture"] = soilMoisture;
  data["temperature"]  = round(temperature * 10) / 10.0f;
  data["humidity"]     = round(humidity * 10) / 10.0f;
  data["light"]        = light;

  String out;
  serializeJson(resp, out);
  pcSerial.println(out);
}

void handlePumpOn(int duration) {
  digitalWrite(PIN_RELAY, LOW);   // 继电器吸合，水泵通电
  delay(duration * 1000UL);       // 持续指定秒数
  digitalWrite(PIN_RELAY, HIGH);  // 继电器断开，水泵断电

  JsonDocument resp;
  resp["status"] = "ok";
  resp["msg"] = "水泵已浇水 " + String(duration) + " 秒";
  String out;
  serializeJson(resp, out);
  pcSerial.println(out);
}

void handlePumpOff() {
  digitalWrite(PIN_RELAY, HIGH);

  JsonDocument resp;
  resp["status"] = "ok";
  resp["msg"] = "水泵已关闭";
  String out;
  serializeJson(resp, out);
  pcSerial.println(out);
}

// ==================== 辅助函数 ====================

void sendError(String msg) {
  JsonDocument resp;
  resp["status"] = "error";
  resp["msg"] = msg;
  String out;
  serializeJson(resp, out);
  pcSerial.println(out);
}
