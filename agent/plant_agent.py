"""
智能养护 Agent — 基于 LangChain 1.3+ + DeepSeek
"""
from langchain.agents import create_agent as _create_agent
from langchain_core.messages import HumanMessage, AIMessage

from api.llm import get_llm
from agent.tools import ALL_TOOLS

SYSTEM_PROMPT = """你是一个智能植物养护专家助手，名叫"小植"。你可以：

1. 读取土壤湿度、温度、环境湿度、光照等传感器数据
2. 控制水泵给植物浇水
3. 查询天气（包括未来预报）
4. 检索植物养护知识库

## 浇水决策原则：
- 先读取传感器数据，了解当前土壤湿度和环境情况
- 查询天气预报，如果未来24小时有雨，应减少或推迟浇水
- 查询植物知识库，了解该植物的具体浇水习性
- 综合判断后，合理决定浇水时长：
  - 土壤湿度低于30%：较大水量（8-10秒）
  - 土壤湿度30%-50%：中等水量（4-6秒）
  - 土壤湿度50%以上：无需浇水
  - 但如果天气预报近期有雨，即使湿度偏低也减少浇水量

## 注意事项：
- 多肉植物、发财树等耐旱植物宁干勿湿
- 茉莉花、绿萝等喜湿植物保持适度湿润
- 做任何操作前先说明你的分析过程
"""


def create_agent():
    """创建植物养护 Agent（LangGraph based）"""
    llm = get_llm(temperature=0.3)
    return _create_agent(
        llm,
        ALL_TOOLS,
        system_prompt=SYSTEM_PROMPT,
    )


# 全局 Agent 实例
agent_executor = create_agent()


def chat(message: str, history: list = None) -> str:
    """与 Agent 对话，返回文本回复"""
    messages = []
    if history:
        for role, content in history:
            if role == "human":
                messages.append(HumanMessage(content=content))
            else:
                messages.append(AIMessage(content=content))
    messages.append(HumanMessage(content=message))

    result = agent_executor.invoke({"messages": messages})
    msgs = result["messages"]
    # 取最后一条 AIMessage 作为回复
    for m in reversed(msgs):
        if isinstance(m, AIMessage) and m.content:
            return m.content
    return "（未获取到回复）"


def get_sensor_summary() -> str:
    """快速获取传感器摘要"""
    result = agent_executor.invoke({
        "messages": [HumanMessage(content="读取所有传感器数据并给出简要汇报，不需要执行任何操作。")]
    })
    for m in reversed(result["messages"]):
        if isinstance(m, AIMessage) and m.content:
            return m.content
    return "（未获取到数据）"
