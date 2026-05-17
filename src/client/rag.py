from typing import List, Union
from pathlib import Path
from uuid import uuid4
import json

import chromadb
from openai import OpenAI

from src.model.config import EmbeddingConfig, RagConfig
from src.log.logging_config import setup_logger


logger = setup_logger("rag")


class EmbeddingFunction:
    def __init__(self):
        config = EmbeddingConfig()

        self.client = OpenAI(api_key=config.api_key, base_url=config.base_url)
        self.model = config.embedding_model

    def name(self) -> str:
        return self.model

    def _embed(self, input: List[str]) -> List[List[float]]:
        if isinstance(input, str):
            input = [input]
        resp = self.client.embeddings.create(
            model=self.model,
            input=input
        )
        return [item.embedding for item in resp.data]

    def __call__(self, input: List[str]) -> List[List[float]]:
        return self._embed(input)

    def embed_documents(self, input: List[str]) -> List[List[float]]:
        return self._embed(input)

    def embed_query(self, input: Union[str, List[str]]) -> List[List[float]]:
        return self._embed(input)
    

class RagClient:
    def __init__(self):
        config = RagConfig()

        self.db = chromadb.PersistentClient(path=config.persist_directory)
        self.embedding_function = EmbeddingFunction()
        self.collection = self.db.get_or_create_collection(
            name="memory",
            embedding_function=self.embedding_function
        )
        self.retrieval_threshold = config.retrieval_threshold
        self.top_k = config.top_k

    async def retrieval(self, query: str):
        try: 
            results = self.collection.query(
                query_texts=[query],
                n_results=self.top_k
            )
        except Exception as e:
            logger.error(f"query: {query}查询失败: {e}")
            return [[] for _ in query]
        
        return results
    
    async def add_or_update(self, item):
        """
        item格式要求：
        {
            "id": id,
            "document": document,
            "metadata": {
                "1": 1
            }
        }
        """
        logger.info(f"新增或更新: {item["id"]}-{item["document"]}")
        self.collection.upsert(
            ids=[item["id"]],
            documents=[item["document"]],
            metadatas=[item["metadata"]]
        )

    
    async def delete(self, target_id: str):
        logger.info(f"删除: {target_id}")
        self.collection.delete(ids=[target_id])  

    async def get_metadata(self, target_id: str) -> dict:
        result = self.collection.get(ids=[target_id])
        return result["metadatas"][0]

