# 显示架构 = 显示依赖 + 控制反转
import os
from dotenv import load_dotenv
from config.settings import settings
from llm.client import SibuchenLLM
from agent.core import WenJian

def creat_wenjian(tools:list = None, max_steps: int = 5) -> WenJian:
    # 工厂函数：一键创建并配置好WenJian
    # 实现：内部灵活性（解耦）+ 外部简洁调用
    # 内部自动处理：配置检查 -> LLM初始化 -> 创建执行器 -> 注册默认工具

    # 1.环境加载与验证
    load_dotenv()
    try:
        settings.validate()
    except ValueError as e:
        raise RuntimeError(f"配置错误: {e}")

    # 2.初始化LLM
    llm_client = SibuchenLLM()

    # 3.创建核心Agent(Agent = LLM + Tools + History + Core)
    agent = WenJian(llm_client=llm_client, max_steps=max_steps)

    # 4.动态注册传入的工具
    if tools:
        for tool in tools:
            agent.register_tool(
                name=tool["name"],
                description=tool["desc"],
                func=tool["func"]
            )
    return agent
