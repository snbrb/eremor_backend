
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import UnstructuredMarkdownLoader
from pathlib import Path
from constants import KNOWLEDGE_DIR







def load_documents() -> list[Document]:
    documents = []
    for file_path in KNOWLEDGE_DIR.glob("*.md"):
        if file_path.is_file():
            content = file_path.read_text(encoding="utf-8")
            document = Document(
                page_content=content,
                metadata={
                    "source": file_path.name,
                    "path": str(file_path),
                }
            )
            documents.append(document)
        
            
    return split_documents(documents=documents)

def split_documents(documents: list[Document]) -> list[Document]:
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=300,
            chunk_overlap=50
        )
        return splitter.split_documents(documents)


docs = load_documents();
for doc in docs:
     print(doc.metadata)
     print(doc.page_content.title)

