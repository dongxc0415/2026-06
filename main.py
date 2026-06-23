"""
智能植物养护系统 — 入口
    streamlit run ui/app.py
    python main.py          # 命令行交互模式
"""
import sys
from agent.plant_agent import create_agent, chat
from hardware.sim import get_hardware, SimulatedHardware
from config import SIMULATE_HARDWARE


def run_cli():
    """命令行交互模式"""
    print("=" * 50)
    print("🌿 智能植物养护系统 (CLI模式)")
    print("=" * 50)

    if SIMULATE_HARDWARE:
        hw = get_hardware()
        hw.start()
        print("[硬件模拟器已启动]")

    agent = create_agent()
    history = []

    print('\n输入指令，如: "查看植物状态" / "需要浇水吗" / "茉莉花怎么养"')
    print('输入 "quit" 退出\n')

    while True:
        try:
            user_input = input("🧑 > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n再见！")
            break

        if user_input.lower() in ("quit", "exit", "q"):
            print("再见！")
            break
        if not user_input:
            continue

        print("🤖 小植思考中...")
        result = agent.invoke({
            "input": user_input,
            "chat_history": history,
        })
        response = result["output"]
        print(f"🤖 > {response}\n")

        history.append(("human", user_input))
        history.append(("ai", response))


def main():
    print("请使用以下方式启动:")
    print("  Web界面: streamlit run ui/app.py")
    print("  命令行:  python main.py cli")

    if len(sys.argv) > 1 and sys.argv[1] == "cli":
        run_cli()
    else:
        print("\n提示: 添加 'cli' 参数进入命令行模式")


if __name__ == "__main__":
    main()
