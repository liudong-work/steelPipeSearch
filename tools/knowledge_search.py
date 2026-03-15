"""知识库检索工具"""
from langchain_core.tools import tool

from knowledge.vectorstore import search


@tool
def knowledge_search(query: str) -> str:
    """搜索钢管知识库，用于回答钢管标准、材质性能、用途、生产工艺等专业知识问题。
    输入应为与钢管知识相关的问题或关键词。"""
    try:
        docs = search(query)
        if not docs:
            return "知识库中暂未找到相关内容。建议上传相关文档后再试。"
        results = []
        for i, doc in enumerate(docs, 1):
            source = doc.metadata.get("source", "未知来源")
            results.append(f"[{i}] 来源: {source}\n{doc.page_content}")
        return "\n\n---\n\n".join(results)
    except Exception as e:
        return f"知识库检索出错: {e}"
