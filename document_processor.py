import os
from langchain_community.document_loaders import PyPDFLoader, TextLoader, DirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import SentenceTransformerEmbeddings
from langchain_community.vectorstores import Chroma
from config import Config

class DocumentProcessor:
    def __init__(self):
        Config.ensure_directories()
        self._embeddings = None
        self.vector_store = None
    
    @property
    def embeddings(self):
        if self._embeddings is None:
            model_path = os.path.join(os.path.dirname(__file__), "models", Config.EMBEDDING_MODEL)
            if os.path.exists(model_path):
                self._embeddings = SentenceTransformerEmbeddings(model_name=model_path)
            else:
                self._embeddings = SentenceTransformerEmbeddings(model_name="paraphrase-multilingual-MiniLM-L12-v2")
        return self._embeddings
    
    def load_documents(self, directory="documents"):
        loaders = []
        
        pdf_loader = DirectoryLoader(
            directory,
            glob="**/*.pdf",
            loader_cls=PyPDFLoader
        )
        loaders.append(pdf_loader)
        
        txt_loader = DirectoryLoader(
            directory,
            glob="**/*.txt",
            loader_cls=TextLoader
        )
        loaders.append(txt_loader)
        
        docs = []
        for loader in loaders:
            try:
                docs.extend(loader.load())
            except Exception as e:
                print(f"Error loading documents: {e}")
        
        return docs
    
    def split_documents(self, docs, chunk_size=500, chunk_overlap=50):
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len
        )
        return text_splitter.split_documents(docs)
    
    def create_vector_store(self, docs):
        self.vector_store = Chroma.from_documents(
            documents=docs,
            embedding=self.embeddings,
            persist_directory=Config.VECTOR_DB_PATH
        )
        self.vector_store.persist()
        return self.vector_store
    
    def load_vector_store(self):
        if os.path.exists(Config.VECTOR_DB_PATH):
            self.vector_store = Chroma(
                persist_directory=Config.VECTOR_DB_PATH,
                embedding_function=self.embeddings
            )
        return self.vector_store
    
    def search(self, query, k=4):
        if not self.vector_store:
            self.load_vector_store()
        
        if not self.vector_store:
            return []
        
        return self.vector_store.similarity_search(query, k=k)