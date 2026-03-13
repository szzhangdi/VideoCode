"""
跨境电商智能选品 Agent — 入口文件

运行方式：
    uv run main.py

依赖：在同目录下创建 .env 文件，写入：
    OPENROUTER_API_KEY=your_api_key_here
"""

from agent import ReActAgent
from tools import (
    search_trending_products,
    get_product_details,
    analyze_competitors,
    calculate_fba_profit,
    generate_selection_report,
)

MODEL = "openai/gpt-4o"

EXAMPLE_TASKS = [
    "帮我找一个适合在亚马逊美国站销售的家居小物，利润率要求高于30%",
    "分析一下厨房类目有没有适合新手卖家的低竞争商品",
    "我想在宠物用品类目做亚马逊，帮我找3个潜力选品并测算利润",
]


def main():
    print("=" * 55)
    print("   跨境电商智能选品 Agent (亚马逊平台)")
    print("=" * 55)
    print("\n示例任务：")
    for i, task in enumerate(EXAMPLE_TASKS, 1):
        print(f"  {i}. {task}")
    print()

    user_task = input("请输入你的选品需求：").strip()
    if not user_task:
        user_task = EXAMPLE_TASKS[0]
        print(f"使用示例任务：{user_task}")

    tools = [
        search_trending_products,
        get_product_details,
        analyze_competitors,
        calculate_fba_profit,
        generate_selection_report,
    ]

    agent = ReActAgent(tools=tools, model=MODEL, project_directory=".")
    final_answer = agent.run(user_task)

    print("\n\n" + "=" * 55)
    print("✅ 选品分析完成")
    print("=" * 55)
    print(final_answer)


if __name__ == "__main__":
    main()
