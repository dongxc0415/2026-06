"""
植物智能养护系统 — Streamlit Web 界面
启动方式: streamlit run ui/app.py
"""
import time
import streamlit as st
from agent.plant_agent import chat as agent_chat
from hardware.sim import get_hardware, SimulatedHardware
from config import SIMULATE_HARDWARE

st.set_page_config(
    page_title="智能植物养护系统",
    page_icon="🌿",
    layout="wide",
)

st.title("🌿 基于 LLM Agent 的智能植物养护系统")

# ========== 侧边栏：传感器面板 ==========
with st.sidebar:
    st.header("📡 传感器实时数据")

    if SIMULATE_HARDWARE:
        hw = get_hardware()
        sensors = hw.read_sensors()

        col1, col2 = st.columns(2)
        with col1:
            moisture = sensors["soil_moisture"]
            st.metric("土壤湿度", f"{moisture:.1f}%")
            if moisture < 30:
                st.warning("土壤偏干")
            elif moisture > 80:
                st.info("土壤湿润")

            st.metric("光照强度", f"{sensors['light']:.1f}%")

        with col2:
            st.metric("环境温度", f"{sensors['temperature']:.1f}°C")
            st.metric("环境湿度", f"{sensors['humidity']:.1f}%")

        st.divider()
        pump_status = "运行中" if hw.pump_running else "待机"
        st.caption(f"水泵状态: {pump_status}")

        st.divider()
        st.header("手动控制")
        duration = st.slider("浇水时长(秒)", 1, 15, 5)
        if st.button("手动浇水", use_container_width=True):
            hw.pump_on(duration)
            st.success(f"浇水 {duration} 秒")
            time.sleep(0.5)
            st.rerun()
    else:
        st.info("真实硬件模式")

# ========== 主区域：Agent 对话 ==========
st.header("与小植对话")

st.markdown("""
我是你的智能植物养护助手 **小植**, 我可以：
- 查看传感器数据
- 自动判断是否需要浇水并执行
- 查询天气预报辅助决策
- 检索植物养护知识
---
""")

# 初始化聊天记录
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant",
         "content": "你好！我是小植，你的智能植物养护助手。你可以让我查看植物状态、帮你浇水、或者询问养护知识。比如：\"帮我看看土壤湿度\"、\"检查一下要不要浇水\"、\"茉莉花怎么养护？\""}
    ]
if "history" not in st.session_state:
    st.session_state.history = []

# 渲染历史消息
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 用户输入
if prompt := st.chat_input("输入指令，如：查看植物状态 / 需要浇水吗 / 茉莉花怎么养"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("小植思考中..."):
            output = agent_chat(prompt, st.session_state.history)
            st.markdown(output)

    st.session_state.messages.append({"role": "assistant", "content": output})
    st.session_state.history.append(("human", prompt))
    st.session_state.history.append(("ai", output))

    st.rerun()
