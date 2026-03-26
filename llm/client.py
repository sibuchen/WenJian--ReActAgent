import os
from openai import OpenAI
from typing import List,Dict
from config.settings import settings

class SibuchenLLM:
    # LLM客户端 兼容 OPenAI 接口
    def __init__(self):
        self.model = settings.LLM_MODEL_ID
        self.client = OpenAI(
            api_key=settings.LLM_API_KEY,
            base_url=settings.LLM_BASE_URL,
            timeout=settings.LLM_TIMEOUT
        )

    def think(self, messages: List[Dict[str, str]], temperature: float = 0.6) -> str:
        # 调用LLM进行思考，并返回其响应
        print(f"🧠 正在调用 {self.model} 模型...")
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                # 强制熔断（强制停止词），防止LLM输出Observation
                stop=["Observation:", "\nObservation:", "Observation："],
                stream=True
            )

            # 处理流式响应
            print("✅ LLM响应成功：")
            collected_content = []
            for chunk in response:
                content = chunk.choices[0].delta.content or ""
                # 打印流式内容
                print(content, end="", flush=True)
                collected_content.append(content)
            print()
            return "".join(collected_content)

        except Exception as e:
            print(f"❌ LLM响应错误：{e}")
            return None

