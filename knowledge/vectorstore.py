"""向量库管理：入库、检索"""
from typing import List

from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
import chromadb

from config import settings

_vectorstore = None


def _get_embedding_model() -> OpenAIEmbeddings:
    api_key = settings.EMBEDDING_API_KEY or settings.LLM_API_KEY
    base_url = settings.EMBEDDING_BASE_URL or settings.LLM_BASE_URL
    return OpenAIEmbeddings(
        model=settings.EMBEDDING_MODEL,
        openai_api_key=api_key,
        openai_api_base=base_url,
    )


def get_vectorstore():
    """获取或初始化向量库"""
    global _vectorstore
    if _vectorstore is not None:
        return _vectorstore

    from langchain_community.vectorstores import Chroma

    embedding = _get_embedding_model()
    _vectorstore = Chroma(
        collection_name="steel_pipe_knowledge",
        embedding_function=embedding,
        persist_directory=settings.CHROMA_PERSIST_DIR,
    )
    return _vectorstore


def add_documents(docs: List[Document]) -> int:
    """将文档分块添加到向量库"""
    if not docs:
        return 0
    vs = get_vectorstore()
    vs.add_documents(docs)
    return len(docs)


def search(query: str, top_k: int | None = None) -> List[Document]:
    """相似度检索"""
    vs = get_vectorstore()
    k = top_k or settings.RETRIEVAL_TOP_K
    return vs.similarity_search(query, k=k)


def reset_vectorstore():
    """清空向量库（重建时使用）"""
    global _vectorstore
    _vectorstore = None
    import shutil
    from pathlib import Path
    persist = Path(settings.CHROMA_PERSIST_DIR)
    if persist.exists():
        shutil.rmtree(persist)
