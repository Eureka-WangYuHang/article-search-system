from langchain.chains import RetrievalQA
from langchain_community.chat_models import ChatOpenAI
from config import Config

try:
    from llm_api import get_llm
except ImportError:
    pass


class RAGChain:
    def __init__(self, vector_store):
        self.vector_store = vector_store
        self.llm = self._init_llm()
        self.qa_chain = None

    def _init_llm(self):
        try:
            llm = get_llm(
                api_type=Config.API_TYPE,
                api_key=Config.API_KEY,
                model_name=Config.API_MODEL,
                api_base_url=Config.API_BASE_URL,
                temperature=Config.TEMPERATURE,
                max_tokens=Config.MAX_NEW_TOKENS,
                timeout=Config.API_TIMEOUT
            )
            return llm
        except Exception as e:
            raise RuntimeError(f"Failed to initialize LLM: {e}")

    def create_qa_chain(self):
        if not self.vector_store:
            raise ValueError("Vector store not initialized")

        llm = ChatOpenAI(
            api_key=Config.API_KEY,
            base_url=Config.API_BASE_URL,
            model=Config.API_MODEL,
            temperature=Config.TEMPERATURE,
            max_tokens=Config.MAX_NEW_TOKENS
        )

        self.qa_chain = RetrievalQA.from_chain_type(
            llm=llm,
            chain_type="stuff",
            retriever=self.vector_store.as_retriever(search_kwargs={"k": 4}),
            return_source_documents=True
        )
        return self.qa_chain

    def query(self, question):
        if not self.qa_chain:
            self.create_qa_chain()

        result = self.qa_chain({"query": question})
        return {
            "answer": result["result"],
            "sources": [doc.metadata.get("source", "Unknown") for doc in result.get("source_documents", [])]
        }
