"""
PC ↔ STM32 JSON 通信协议

指令格式:
  发送: {"cmd": "read_sensors"} 或 {"cmd": "pump_on", "duration": 5}
  响应: {"status": "ok", "data": {...}} 或 {"status": "error", "msg": "..."}

传感器数据字段:
  soil_moisture: 土壤湿度 (0-100%)
  temperature:   环境温度 (°C)
  humidity:      环境湿度 (%RH)
  light:         光照强度 (0-100%)
"""
import json


def build_command(cmd: str, **params) -> str:
    """构建发送给STM32的JSON指令"""
    msg = {"cmd": cmd}
    msg.update(params)
    return json.dumps(msg) + "\n"


def parse_response(raw: str) -> dict:
    """解析STM32返回的JSON响应"""
    try:
        data = json.loads(raw.strip())
        return data
    except json.JSONDecodeError:
        return {"status": "error", "msg": f"解析失败: {raw[:100]}"}


# ---------- 预定义指令 ----------

CMD_READ_SENSORS = '{"cmd": "read_sensors"}\n'

def cmd_pump_on(duration: int = 5) -> str:
    return build_command("pump_on", duration=duration)

def cmd_pump_off() -> str:
    return build_command("pump_off")
