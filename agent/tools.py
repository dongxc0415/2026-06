"""
Agent 工具集 — 连接硬件传感器、天气API、植物知识库
"""
from langchain.tools import tool

from config import SIMULATE_HARDWARE
from api.weather import get_weather_for_agent
from knowledge.plant_db import search_knowledge

if SIMULATE_HARDWARE:
    from hardware.sim import get_hardware
else:
    import serial
    import threading
    from hardware.protocol import build_command, parse_response

    class SerialClient:
        """STM32 串口客户端，线程安全的持久连接"""
        def __init__(self):
            self._lock = threading.Lock()
            self._serial = None

        def _ensure_connected(self):
            if self._serial is None or not self._serial.is_open:
                from config import SERIAL_PORT, SERIAL_BAUDRATE
                self._serial = serial.Serial(
                    SERIAL_PORT, SERIAL_BAUDRATE, timeout=10
                )

        def send(self, cmd: str, **params) -> dict:
            with self._lock:
                self._ensure_connected()
                self._serial.write(build_command(cmd, **params).encode())
                raw = self._serial.readline().decode()
                return parse_response(raw)

        def close(self):
            if self._serial and self._serial.is_open:
                self._serial.close()

    _stm32 = SerialClient()

    def _send_cmd(cmd: str, **params) -> dict:
        return _stm32.send(cmd, **params)


# ==================== Tool 1: 读取传感器 ====================

@tool
def read_sensors() -> dict:
    """
    读取所有传感器当前数据。
    返回: soil_moisture (土壤湿度0-100%), temperature (环境温度°C),
          humidity (环境湿度%), light (光照强度0-100%)
    使用时机: 每次做浇水决策前必须调用此工具获取最新数据。
    """
    if SIMULATE_HARDWARE:
        hw = get_hardware()
        return hw.read_sensors()
    else:
        result = _send_cmd("read_sensors")
        return result.get("data", result)


# ==================== Tool 2: 开启水泵 ====================

@tool
def turn_on_pump(duration: int = 5) -> str:
    """
    开启水泵进行浇水。
    参数:
        duration: 浇水时长(秒)，默认5秒。土壤很干时可增加到8-10秒。
    返回: 浇水操作的结果描述。
    使用时机: 综合分析土壤湿度、天气、植物习性后决定浇水时调用。
    """
    if SIMULATE_HARDWARE:
        hw = get_hardware()
        hw.pump_on(duration)
        return f"水泵已开启，持续浇水 {duration} 秒"
    else:
        result = _send_cmd("pump_on", duration=duration)
        return result.get("msg", str(result))


# ==================== Tool 3: 关闭水泵 ====================

@tool
def turn_off_pump() -> str:
    """
    立即停止水泵浇水。
    使用时机: 紧急情况需要停止浇水时调用。
    """
    if SIMULATE_HARDWARE:
        hw = get_hardware()
        hw.pump_off()
        return "水泵已关闭"
    else:
        result = _send_cmd("pump_off")
        return result.get("msg", str(result))


# ==================== Tool 4: 查询天气 ====================

@tool
def get_weather(city: str = "北京") -> dict:
    """
    查询当前天气和未来3天天气预报。
    参数:
        city: 城市名称，如"北京"、"上海"。
    返回: 实时天气 + 未来3天预报。
    使用时机: 做浇水决策时，用于判断未来是否有降雨，避免浇水后下雨导致烂根。
    """
    return get_weather_for_agent(city)


# ==================== Tool 5: 检索植物知识 ====================

@tool
def search_plant_knowledge(query: str) -> list[dict]:
    """
    检索植物养护知识库，获取某种植物的浇水习性、适宜湿度、温度、光照等信息。
    参数:
        query: 搜索查询，如"茉莉花浇水"、"多肉植物养护"。
    返回: 相关的植物养护知识文档。
    使用时机: 用户询问某种植物的养护方法时，或需要了解植物习性来做浇水决策时。
    """
    return search_knowledge(query)


# ==================== 工具列表 ====================

ALL_TOOLS = [
    read_sensors,
    turn_on_pump,
    turn_off_pump,
    get_weather,
    search_plant_knowledge,
]
