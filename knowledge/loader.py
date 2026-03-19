"""文档加载与文本分块"""
from pathlib import Path
from typing import List

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

from config import settings


def _load_single_file(filepath: Path) -> List[Document]:
    """根据文件扩展名加载单个文档"""
    suffix = filepath.suffix.lower()
    metadata = {"source": str(filepath.name)}

    if suffix == ".pdf":
        from langchain_community.document_loaders import PyPDFLoader
        return PyPDFLoader(str(filepath)).load()
    elif suffix in (".docx", ".doc"):
        from langchain_community.document_loaders import Docx2txtLoader
        return Docx2txtLoader(str(filepath)).load()
    elif suffix in (".xlsx", ".xls"):
        import openpyxl
        wb = openpyxl.load_workbook(filepath, read_only=True, data_only=True)
        parts = []
        for sheet in wb.worksheets:
            for row in sheet.iter_rows(values_only=True):
                parts.append(" ".join(str(c) for c in row if c is not None))
        wb.close()
        text = "\n".join(parts)
        return [Document(page_content=text, metadata=metadata)] if text.strip() else []
    elif suffix == ".txt":
        text = filepath.read_text(encoding="utf-8")
        return [Document(page_content=text, metadata=metadata)]
    elif suffix == ".md":
        text = filepath.read_text(encoding="utf-8")
        return [Document(page_content=text, metadata=metadata)]
    else:
        return []


def load_documents(directory: str | None = None) -> List[Document]:
    """从目录加载所有支持格式的文档"""
    doc_dir = Path(directory or settings.KNOWLEDGE_DOCS_DIR)
    if not doc_dir.exists():
        doc_dir.mkdir(parents=True, exist_ok=True)
        return []

    all_docs: List[Document] = []
    supported = {".pdf", ".docx", ".doc", ".xlsx", ".xls", ".txt", ".md"}
    for f in doc_dir.iterdir():
        if f.suffix.lower() in supported:
            try:
                docs = _load_single_file(f)
                all_docs.extend(docs)
            except Exception as e:
                print(f"加载文件 {f.name} 失败: {e}")
    return all_docs


def split_documents(docs: List[Document]) -> List[Document]:
    """将文档切分为小块"""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.CHUNK_SIZE,
        chunk_overlap=settings.CHUNK_OVERLAP,
        separators=["\n\n", "\n", "。", "；", " ", ""],
    )
    return splitter.split_documents(docs)
