import os
from dotenv import load_dotenv
from langchain_community.document_loaders import YoutubeLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import FAISS
from langchain.chains import ConversationalRetrievalChain
from langchain.memory import ConversationBufferMemory

load_dotenv(dotenv_path=".env")

class RAGService:
    def __init__(self):
        self.vector_store = None
        self.chain = None
        self.memory = ConversationBufferMemory(
            memory_key="chat_history", 
            return_messages=True
        )

    def process_video(self, video_url: str):
        """Downloads transcript, chunks it, and creates a vector store."""
        try:
            # 1. Load Data
            loader = YoutubeLoader.from_youtube_url(video_url, add_video_info=False)
            transcript = loader.load()

            # 2. Split Text (Optimized chunk size)
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=1000, 
                chunk_overlap=200
            )
            docs = text_splitter.split_documents(transcript)

            # 3. Embed & Store
            embeddings = OpenAIEmbeddings()
            # In production, use Pinecone here. For now, FAISS is faster for local dev.
            self.vector_store = FAISS.from_documents(docs, embeddings)

            # 4. Create Chain with MMR (from your improvements list)
            # MMR ensures we get diverse context, preventing repetitive answers
            retriever = self.vector_store.as_retriever(
                search_type="mmr", 
                search_kwargs={"k": 5, "fetch_k": 10}
            )

            llm = ChatOpenAI(model_name="gpt-4o-mini", temperature=0.2)
            
            self.chain = ConversationalRetrievalChain.from_llm(
                llm=llm,
                retriever=retriever,
                memory=self.memory,
                verbose=True
            )
            return True, "Video processed successfully."
        except Exception as e:
            return False, str(e)

    def get_response(self, question: str):
        if not self.chain:
            return "Please process a YouTube video first."
        
        response = self.chain.invoke({"question": question})
        return response['answer']