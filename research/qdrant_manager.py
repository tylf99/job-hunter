import os
from typing import List, Dict
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from qdrant_client.http import models
from langchain_openai import OpenAIEmbeddings

load_dotenv()

class QdrantManager:
    def __init__(self, collection_name: str = "experiences"):
        self.collection_name = collection_name
        # Using local storage as per user preference
        self.client = QdrantClient(path="qdrant_storage")
        self.embeddings = OpenAIEmbeddings(
            openai_api_key=os.getenv("OPENROUTER_API_KEY"),
            openai_api_base="https://openrouter.ai/api/v1",
            model="text-embedding-3-small"
        )
        self._ensure_collection()

    def _ensure_collection(self):
        collections = self.client.get_collections().collections
        exists = any(c.name == self.collection_name for c in collections)
        if not exists:
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=models.VectorParams(
                    size=1536, # Size for text-embedding-3-small
                    distance=models.Distance.COSINE
                )
            )

    def add_experiences(self, texts: List[str], metadatas: List[Dict] = None):
        """
        Embeds and adds texts to the collection.
        """
        if not metadatas:
            metadatas = [{} for _ in texts]
        
        vectors = self.embeddings.embed_documents(texts)
        points = [
            models.PointStruct(
                id=i, 
                vector=vector, 
                payload={"text": text, **metadata}
            )
            for i, (vector, text, metadata) in enumerate(zip(vectors, texts, metadatas))
        ]
        self.client.upsert(collection_name=self.collection_name, points=points)

    def search_relevant_context(self, query: str, limit: int = 3) -> List[str]:
        """
        Retrieves relevant experiences for a given query.
        """
        query_vector = self.embeddings.embed_query(query)
        hits = self.client.search(
            collection_name=self.collection_name,
            query_vector=query_vector,
            limit=limit
        )
        return [hit.payload["text"] for hit in hits]

if __name__ == "__main__":
    manager = QdrantManager()
    # manager.add_experiences(["I have 5 years of experience in Python and AI."])
    # context = manager.search_relevant_context("Tell me about your Python experience")
    # print(context)
