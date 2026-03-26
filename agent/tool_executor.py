from typing import Dict,Any,Callable

class SibuchenToolExecutor:
    # 一个通用的工具执行器 负责管理和执行工具 支持动态注册工具 可以被不同的Agent复用
    def __init__(self):
        # 存储格式：{"工具名":{"description":"描述","func":函数对象}}
        self.tools:Dict[str,Dict[str,Any]] = {}

    def registerTool(self, name:str, description:str, func:Callable):
        """
        向工具箱注册一个新工具
        :param name:工具名字。对应 Prompt 中的 Action 名称
        :param description:工具描述（发送给 LLM 用于决策）
        :param func:实际执行的 Python 函数
        """
        if name in self.tools:
            print(f"⚠️ 工具 '{name}' 已存在，将被覆盖。")

        self.tools[name] = {"description":description, "func":func}
        print(f"🛠️ 工具 '{name}' 已注册。")

    def getTool(self, name:str) -> Callable:
        """
        根据工具名字 获取一个工具执行函数。
        :return: 函数对象 / None
        """
        return self.tools.get(name, {}).get("func")

    def getAvailableTools(self) -> str:
        """
        获取所有可用的工具 的格式化描述字符串 直接提交给LLM 使之知道有哪些可用工具
        :return: 格式化的工具列表字符串
        """
        if not self.tools:
            return "⚠️ 暂无可用工具"

        return "\n".join([
            f"- {name}:{info['description']}"
            for name, info in self.tools.items()
        ])
