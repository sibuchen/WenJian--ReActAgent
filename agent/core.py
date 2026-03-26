import re
from typing import List, Callable
# 导入ToolExecutor
from agent.tool_executor import SibuchenToolExecutor
from llm import SibuchenLLM
from agent.prompt import REACT_PROMPT_TEMPLATE

class WenJian:
    def __init__(self, llm_client: SibuchenLLM, max_steps: int=5):
        self.llm = llm_client
        self.max_steps = max_steps
        # 实例化独立的工具执行器
        self.executor = SibuchenToolExecutor()
        # 保存当前推理过程 (Thought, Action, Observation)
        self.history: List[str] = []
        # 保存多轮对话历史 (用户, 助手)
        self.chat_history: List[str] = []

    # 代理方法：允许外部向Agent注册工具。底层调用 executor 的 registerTool
    def register_tool(self, name: str, description: str, func: Callable):
        self.executor.registerTool(name, description, func)

    # LLM输出解析器1
    def _parse_output(self, text: str):
        # LLM的回复 -- 思考过程 + 行动指令（字符串）
        if not text:
            return None, None

        # 提取 Thought
        thought_match = re.search(r"Thought:\s*(.*?)(?=\nAction:|$)", text, re.DOTALL)
        # 提取 Action
        # 注意：Action 可能是最后一行，或者后面跟着多余内容，我们尽量匹配到第一个完整的 Action[]
        action_match = re.search(r"Action:\s*(.*?)(?=\nObservation:|\nThought:|$)", text, re.DOTALL)

        thought = thought_match.group(1).strip() if thought_match else None
        action = action_match.group(1).strip() if action_match else None
        return thought, action

    # LLM输出解析器2
    def _parse_action_cmd(self, action_text: str):
        # 行动指令（字符串）-- 工具名 + 参数
        if not action_text:
            return None, None

        # 预清理：去除可能存在的反引号、引号和多余空白
        action_text = action_text.strip().strip("`").strip("'").strip('"')

        # 匹配 Name[Args]
        # 允许工具名包含字母数字下划线，参数部分匹配到最后一个闭合的中括号
        match = re.match(r"(\w+)\[(.*)\]", action_text, re.DOTALL)
        if match:
            name = match.group(1).strip()
            args = match.group(2).strip()
            return name, args
        return None, None

    def run(self, question: str):
        # 每一轮新的提问，我们先清空当前推理记录（单次对话的思考过程）
        self.history = []

        if not self.executor.tools:
            print("❌ 没有注册任何工具 Agent无法完成需要外部信息的任务 Agent终止")
            return None

        for step in range(1, self.max_steps + 1):
            print(f"\n--- 第 {step} 次调用 ---")

            # 1.构建并格式化提示词(将当前对话问题对应的上下文（历史对话 + 当前对话的推理过程）整合)
            tools_desc = self.executor.getAvailableTools()
            # 整合多轮对话历史和本次推理的中间过程
            full_context = self.chat_history + self.history
            history_str = "\n".join(full_context) if full_context else "无历史记录"
            
            # 分离系统提示词和动态信息
            # 将提示词模板拆分为指令部分和任务部分，以便 LLM 更好地响应
            # split()方法用于分割字符串
            system_prompt = REACT_PROMPT_TEMPLATE.split("现在，请开始解决以下具体问题：")[0].format(tools=tools_desc)
            user_prompt = f"现在，请开始解决以下具体问题：\nQuestion:{question}\nHistory:{history_str}"

            # 2.调用LLM
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ]
            response = self.llm.think(messages)

            if not response:
                print("❌ LLM未返回内容 本次调用终止")
                break

            # 模型可能会输出多余的Thought-Action, 需要截断只保留第一对
            match = re.search(r'(Thought:.*?Action:.*?)(?=\n\s*(?:Thought:|Action:|Observation:)|\Z)', response, re.DOTALL)
            if match:
                truncated = match.group(1).strip()
                if truncated != response.strip():
                    response = truncated
                    print("⚠️ 已截断多余的 Thought-Action 对")

            # ⚠️重要：将LLM的本次回复（Thought + Action）存入历史，以便下一次迭代能看到前面的思考过程
            self.history.append(response)

            # 3.解析LLM的输出
            thought, action = self._parse_output(response)

            if thought:
                print(f"🤔 【Thought】(思考): {thought}")

            if not action:
                print("❌ 未解析到Action 本次调用终止")
                self.history.append("Observation: 错误：未解析到Action，请按照 `Thought-Action` 的方式输出。")
                break

            # 4.执行Action
            #   Finish型：任务成功结束
            if action.startswith("Finish"):
                # 引入re.DOTALL，允许匹配多行
                match = re.match(r"Finish\s*\[(.*)\]", action, re.DOTALL)
                if match:
                    final_answer = match.group(1)
                    print(f"🎯 【Finish】(完成): 最终答案: {final_answer}")
                    # 任务完成，将本次完整的对话存入多轮记忆
                    self.chat_history.append(f"用户: {question}")
                    self.chat_history.append(f"助手: {final_answer}")
                    return final_answer
                else:
                    print("❌ Finish格式错误 本次调用终止")
                    self.history.append("Observation: 错误：Finish格式错误，请按照 `Finish[最终答案]` 的方式输出。")
                    break

            #   工具调用型
            tool_name, tool_args = self._parse_action_cmd(action)

            if not tool_name or not tool_args:
                print(f"❌ 无法解析动作指令: {action} 本次调用终止")
                self.history.append("Observation: 错误：Action指令格式无效，请按照 `{{tool_name}}[{{tool_input}}]` 的方式调用工具。")
                break

            print(f"🎬 【Action】(行动): {tool_name}[{tool_args}]")

            #       调用真实工具
            tool_func = self.executor.getTool(tool_name)
            if not tool_func:
                print(f"❌ 未找到名为 {tool_name} 的工具 本次调用终止")
                self.history.append(f"Observation: 错误：未找到名为 {tool_name} 的工具。")
            else:
                print(f"  └─⚙️ 正在调用外部工具: {tool_func}, 参数: {tool_args}")
                try:
                    observation = tool_func(tool_args)
                except Exception as e:
                    observation = f"工具执行出错: {str(e)}"
                
                print(f"👀 【Observation】(反馈): {observation}")
                # 记录反馈结果
                self.history.append(f"Observation: {observation}")

        fallback_msg = "已达最大调用次数，未得出最终结论。"
        print(f"❌ {fallback_msg}")
        self.chat_history.append(f"用户: {question}")
        self.chat_history.append(f"助手: {fallback_msg}")
        return fallback_msg



