"""
STM32 硬件模拟器
在没有真实硬件时，模拟传感器读数和水泵行为，方便开发和演示。
"""
import time
import random
import threading


class SimulatedHardware:
    """模拟 STM32 传感器+水泵"""

    def __init__(self):
        self.soil_moisture = 55.0     # 初始土壤湿度 55%
        self.temperature = 25.0        # 初始温度 25°C
        self.humidity = 60.0           # 初始环境湿度 60%
        self.light = 70.0              # 初始光照 70%
        self.pump_running = False
        self._running = True
        self._lock = threading.Lock()

    def start(self):
        """启动后台模拟线程，数据自然波动"""
        def _run():
            while self._running:
                time.sleep(1)
                with self._lock:
                    # 模拟温度微小波动 ±0.3°C
                    self.temperature += random.uniform(-0.3, 0.3)
                    self.temperature = round(self.temperature, 1)
                    # 环境湿度微小波动
                    self.humidity += random.uniform(-0.5, 0.5)
                    self.humidity = round(max(10, min(95, self.humidity)), 1)
                    # 光照随机波动
                    self.light += random.uniform(-2, 2)
                    self.light = round(max(0, min(100, self.light)), 1)
                    # 土壤湿度缓慢下降（模拟蒸发）
                    if not self.pump_running:
                        self.soil_moisture -= random.uniform(0, 0.1)
                        self.soil_moisture = round(max(5, self.soil_moisture), 1)
                time.sleep(4)  # 每5秒更新一次
        t = threading.Thread(target=_run, daemon=True)
        t.start()

    def read_sensors(self) -> dict:
        with self._lock:
            return {
                "soil_moisture": self.soil_moisture,
                "temperature": self.temperature,
                "humidity": self.humidity,
                "light": self.light,
            }

    def pump_on(self, duration: int = 5):
        """开启水泵并持续指定秒数"""
        self.pump_running = True

        def _run():
            start = time.time()
            while time.time() - start < duration:
                with self._lock:
                    self.soil_moisture += random.uniform(1.5, 3.0)
                    self.soil_moisture = min(100, round(self.soil_moisture, 1))
                time.sleep(1)
            self.pump_running = False

        t = threading.Thread(target=_run, daemon=True)
        t.start()

    def pump_off(self):
        self.pump_running = False

    def stop(self):
        self._running = False


# 全局单例
_hw = SimulatedHardware()

def get_hardware() -> SimulatedHardware:
    return _hw
