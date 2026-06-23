# 基于 LLM Agent 的智能自动浇花系统设计

## 项目简介

将大语言模型 Agent 引入传统自动浇花系统，基于 LangChain + DeepSeek 构建多工具协同智能养护引擎。系统通过 STM32 采集土壤湿度、温湿度、光照等传感器数据，Agent 综合传感器数据、高德天气 API 和 ChromaDB 植物养护知识库（RAG）做出智能浇水决策，通过 Streamlit 提供自然语言交互界面。

## 技术架构

```
┌─────────────────────────────────────────────────────────┐
│                    决策层 (PC)                           │
│  ┌─────────┐  ┌──────────┐  ┌──────────────────────┐  │
│  │ DeepSeek │  │ 高德天气  │  │ ChromaDB RAG 知识库  │  │
│  │   LLM   │  │   API    │  │  (20种植物养护知识)    │  │
│  └────┬────┘  └────┬─────┘  └──────────┬───────────┘  │
│       │            │                   │               │
│  ┌────┴────────────┴───────────────────┴───────────┐   │
│  │              LangChain Agent                     │   │
│  │  read_sensors / turn_on_pump / get_weather /    │   │
│  │  search_plant_knowledge                          │   │
│  └──────────────────────┬───────────────────────────┘   │
│                         │ USB 串口 (JSON)               │
│  ┌──────────────────────┴───────────────────────────┐   │
│  │              Streamlit Web UI                     │   │
│  └──────────────────────────────────────────────────┘   │
├─────────────────────────────────────────────────────────┤
│                    通信层                                │
│         USB 串口 / 模拟器 (JSON 协议)                     │
├─────────────────────────────────────────────────────────┤
│                    感知执行层 (STM32)                     │
│  土壤湿度传感器 │ DHT11 温湿度 │ 光敏传感器 │ 继电器+水泵   │
└─────────────────────────────────────────────────────────┘
```

## 项目结构

```
D:\1\
├── config.py                 # 配置文件 (API Key、串口、阈值)
├── main.py                   # 入口 (Web / CLI)
├── requirements.txt          # Python 依赖
├── README.md                 # 本文件
│
├── agent/                    # Agent 模块
│   ├── tools.py              # 5 个 Tool 定义
│   └── plant_agent.py        # LangGraph Agent 创建与对话接口
│
├── api/                      # 外部 API 模块
│   ├── llm.py                # DeepSeek LLM 接口
│   └── weather.py            # 高德天气 API
│
├── hardware/                 # 硬件通信模块
│   ├── sim.py                # 硬件模拟器 (无硬件时使用)
│   └── protocol.py           # PC ↔ STM32 JSON 通信协议
│
├── knowledge/                # 知识库模块
│   ├── plant_db.py           # ChromaDB 向量数据库 + RAG 检索
│   └── chroma_db/            # 向量库持久化目录
│
├── ui/                       # 前端模块
│   └── app.py                # Streamlit Web 界面
│
├── firmware/                 # STM32 固件
│   ├── platformio.ini        # PlatformIO 项目配置
│   ├── README.md             # 硬件接线说明
│   └── src/
│       └── main.cpp          # STM32 固件源码
│
└── report/                   # 课程设计报告
    ├── 2023级光电综合课程设计模板.doc
    └── 基于LLM_Agent的智能自动浇花系统设计.docx
```

## 环境要求

| 依赖 | 版本 |
|------|------|
| Python | 3.10+ |
| langchain | 1.3+ |
| langgraph | 0.2+ |
| chromadb | 0.5+ |
| streamlit | 1.30+ |
| sentence-transformers | 2.x |
| pyserial | 3.5+ |
| httpx | 0.27+ |

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 API Key

编辑 `config.py`，填入 DeepSeek 和高德 API Key：

```python
DEEPSEEK_API_KEY = "sk-xxx"
GAODE_API_KEY = "xxx"
```

### 3. 启动 Web 界面

```bash
streamlit run ui/app.py
```

浏览器访问 `http://localhost:8501`。

### 4. CLI 模式（可选）

```bash
python main.py cli
```

## 使用说明

### 界面布局

- **左侧边栏**：传感器实时仪表盘 + 水泵手动控制
- **右侧主区域**：Agent 对话窗口

### 对话示例

| 指令 | Agent 行为 |
|------|-----------|
| `查看植物状态` | 调用 read_sensors → 汇报数据 |
| `检查要不要浇水` | 传感器 + 天气 + 知识库 → 决策 |
| `查询北京天气` | 调用高德 API → 展示预报 |
| `茉莉花怎么浇水` | RAG 检索 → 返回养护知识 |
| `我养的是发财树，帮我看看该不该浇水` | 多工具联动 → 综合决策 |

### Agent 决策原则

1. 土壤湿度 < 30% → 较大水量 (8-10s)
2. 土壤湿度 30%-50% → 中等水量 (4-6s)
3. 土壤湿度 > 50% → 无需浇水
4. 未来有雨 → 减少或推迟浇水
5. 多肉/仙人掌等耐旱植物 → 宁干勿湿

## 硬件模式切换

`config.py` 中设置：

```python
SIMULATE_HARDWARE = True   # 模拟模式（无硬件时使用）
SIMULATE_HARDWARE = False  # 真实 STM32 模式
```

切换到真实硬件后，系统通过 USB 串口 (COM3, 115200bps) 与 STM32 通信。

## 通信协议

```
PC → STM32: {"cmd": "read_sensors"}
STM32 → PC: {"status": "ok", "data": {"soil_moisture": 55, "temperature": 25.0, "humidity": 60.0, "light": 70}}

PC → STM32: {"cmd": "pump_on", "duration": 5}
STM32 → PC: {"status": "ok", "msg": "水泵已浇水 5 秒"}

PC → STM32: {"cmd": "pump_off"}
STM32 → PC: {"status": "ok", "msg": "水泵已关闭"}
```

## 知识库收录植物

铜钱草、绣球花、栀子花、茉莉花、绿萝、龟背竹、白掌、常春藤、文竹、吊兰、月季、仙人掌、多肉植物、芦荟、虎皮兰、长寿花、发财树、君子兰、橡皮树、蝴蝶兰（共 20 种）

## STM32 硬件接线

| STM32 引脚 | 连接设备 |
|-----------|---------|
| PA0 | DHT11 DATA |
| PA1 | 土壤湿度传感器 AO |
| PA2 | 光敏传感器 AO |
| PB0 | 继电器 IN |
| PA9/PA10 | USB-TTL RXD/TXD |

详见 `firmware/README.md`。
