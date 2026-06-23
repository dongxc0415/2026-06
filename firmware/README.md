# STM32 固件

## 硬件接线

| STM32 引脚 | 连接设备 | 线色建议 |
|-----------|---------|---------|
| PA0 | DHT11 DATA | 绿 |
| PA1 | 土壤湿度传感器 AO | 黄 |
| PA2 | 光敏传感器 AO | 橙 |
| PB0 | 继电器 IN | 白 |
| PA9 | USB-TTL RXD | — |
| PA10 | USB-TTL TXD | — |
| 3.3V | 各传感器 VCC | 红 |
| GND | 各传感器 GND | 黑 |

继电器: COM 接水泵负极, NO 接电源负极, 水泵正极直连电源正极

## 烧录

1. VS Code 中 PlatformIO 会自动识别此项目
2. 用 USB-TTL 模块连接 STM32 的 PA9/PA10
3. STM32 BOOT0 置 1，按 RESET 进入烧录模式
4. 点 PlatformIO 底部状态栏 `→ Upload`
5. BOOT0 置 0，按 RESET 运行

## 通信协议

```
PC → STM32: {"cmd":"read_sensors"}
STM32 → PC: {"status":"ok","data":{"soil_moisture":55,"temperature":25.0,"humidity":60.0,"light":70}}

PC → STM32: {"cmd":"pump_on","duration":5}
STM32 → PC: {"status":"ok","msg":"水泵已浇水 5 秒"}

PC → STM32: {"cmd":"pump_off"}
STM32 → PC: {"status":"ok","msg":"水泵已关闭"}
```
