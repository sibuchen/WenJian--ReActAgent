import os
from serpapi import SerpApiClient
from config.settings import settings

def search_web(query:str) -> str:
    # 不再使用静态列表TOOLS_REGISTRY来管理工具，改用动态注册和统一管理
    # 一个基于SerpApi的实战网页搜索引擎工具。可以智能地解析搜索结果，优先返回直接答案或知识图谱信息。
    # print(f"🔍 正在执行 [SerpApi] 网页搜索：{query}")

    try:
        client = SerpApiClient({
            "engine":"google",
            "q":query,
            "api_key":settings.SERPAPI_API_KEY,
            # 国家代码
            "gl":"cn",
            # 语言代码
            "hl":"zh-cn"
        })
        results = client.get_dict()

        # 智能解析:优先返回最直接的答案
        if "answer_box_list" in results:
            return "\n".join(results["answer_box_list"])
        if "answer_box" in results and "answer" in results["answer_box"]:
            return results["answer_box"]["answer"]
        if "knowledge_graph" in results and "description" in results["knowledge_graph"]:
            return results["knowledge_graph"]["description"]

        # 如果没用直接答案，返回前3条有机结果
        if "organic_results" in results:
            snippets = []
            for i,res in enumerate(results["organic_results"][:3]):
                title = res.get("title","无标题")
                snippet = res.get("snippet","无摘要")
                snippets.append(f"[{i+1}] {title}\n{snippet}")
            return "\n\n".join(snippets)
        return f"⚠️ 未找到与 {query} 相关搜索结果"

    except Exception as e:
        return f"❌ 搜索发生错误: {str(e)}"
