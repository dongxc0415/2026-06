import os
from dotenv import load_dotenv

load_dotenv()  # 加载 .env 文件中的环境变量

# ========== DeepSeek LLM ==========
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
DEEPSEEK_BASE_URL = "https://api.deepseek.com"
DEEPSEEK_MODEL = "deepseek-chat"

# ========== 高德天气 API ==========
GAODE_API_KEY = os.getenv("GAODE_API_KEY")
GAODE_CITY_CODE = "110000"  # 默认北京，可按需修改或通过IP自动定位

# ========== 硬件串口配置 ==========
SERIAL_PORT = os.getenv("PLANT_SERIAL_PORT", "COM3")
SERIAL_BAUDRATE = 115200
# 设为 True 使用模拟硬件（没有真实STM32时）
SIMULATE_HARDWARE = True

# ========== RAG 知识库 ==========
CHROMA_DB_PATH = os.path.join(os.path.dirname(__file__), "knowledge", "chroma_db")

# ========== 传感器阈值默认值 ==========
DEFAULT_MOISTURE_LOW = 30     # 土壤湿度低于此值触发浇水
DEFAULT_MOISTURE_HIGH = 70    # 土壤湿度高于此值停止浇水
DEFAULT_PUMP_DURATION = 5     # 默认浇水时长（秒）
