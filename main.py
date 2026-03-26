# 显示架构 = 显示依赖 + 控制反转
# 导入 组装工厂
from agent.factory import creat_wenjian
# 导入 工具
from tools.search_tool import search_web

if __name__ == '__main__':
    agent = creat_wenjian(
        tools=[
            {"name":"Search", "desc":"搜索引擎，用于查询实时信息", "func":search_web}
        ]
    )

    # query = "邵阳有哪些好玩的地方？"
    query = "张雪峰怎么了？"

    print(f"\n👤 用户: {query}")
    print("-" * 30)

    result = agent.run(query)

    print("-" * 30)
    print(f"🤖 Agent: {result}")