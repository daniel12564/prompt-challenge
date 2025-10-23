import chromadb
import logging
import numpy as np
from django.conf import settings
from sentence_transformers import SentenceTransformer
from typing import List, Tuple

logger = logging.getLogger(__name__)


class VectorSimilarityService:
    _instance = None
    _initialized = False
    collection_name = 'prompts_collection'

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(VectorSimilarityService, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        if not self._initialized:
            logger.info("Initializing VectorSimilarityService...")
            self.model = SentenceTransformer('all-MiniLM-L6-v2')

            # Use remote ChromaDB if CHROMA_URL is set, otherwise use local
            chroma_url = settings.CHROMA_URL
            if chroma_url and chroma_url != '':
                # Parse the URL properly for chromadb.HttpClient
                if chroma_url.startswith('http://'):
                    host = chroma_url.replace('http://', '')
                elif chroma_url.startswith('https://'):
                    host = chroma_url.replace('https://', '')
                else:
                    host = chroma_url
                
                # Extract host and port separately
                if ':' in host:
                    hostname, port = host.split(':')
                    self.chroma_client = chromadb.HttpClient(host=hostname, port=int(port))
                    logger.info(f"Connected to remote ChromaDB: {hostname}:{port}")
                else:
                    self.chroma_client = chromadb.HttpClient(host=host)
                    logger.info(f"Connected to remote ChromaDB: {host}")
            else:
                self.chroma_client = chromadb.PersistentClient(path='./chroma_db')
                logger.info("Connected to local ChromaDB")

            try:
                self.collection = self.chroma_client.get_collection(name=self.collection_name)
                logger.info(f"Connected to existing collection: {self.collection_name}")
            except Exception:
                self.collection = self.chroma_client.create_collection(
                    name=self.collection_name,
                    metadata={'hnsw:space': 'cosine'}
                )
                logger.info(f"Created new collection: {self.collection_name}")

            self._initialized = True
            logger.info("VectorSimilarityService initialized successfully!")

    def add_prompt_to_collection(self, prompt):
        """Add a prompt to the ChromaDB collection"""
        if not self.collection:
            logger.warning("ChromaDB collection not available, skipping add operation")
            return
            
        try:
            embedding = self.generate_embedding(prompt.prompt)

            metadata = {
                'prompt_id': str(prompt.id),
                'user_id': str(prompt.user.id),
            }

            self.collection.add(
                embeddings=[embedding.tolist()],
                metadatas=[metadata],
                ids=[str(prompt.id)],
                documents=[prompt.prompt]
            )
        except Exception as e:
            logger.error(f'Error adding prompt to ChromaDB: {e}')

    def find_similar_prompts(self, query_text: str, top_k: int = 5, similarity_threshold: float = 0.5) -> List[dict]:
        """Find similar prompts using ChromaDB - returns documents directly"""
        if not self.collection:
            logger.warning("ChromaDB collection not available, returning empty results")
            return []
            
        try:
            collection_count = self.collection.count()
            if collection_count == 0:
                return []

            query_embedding = self.generate_embedding(query_text)

            results = self.collection.query(
                query_embeddings=[query_embedding.tolist()],
                n_results=min(top_k, collection_count),
                include=['distances', 'documents']
            )
            if not results['ids'] or not results['ids'][0]:
                return []

            similar_prompts = []
            for document, distance in zip(results['documents'][0], results['distances'][0]):
                similarity = 1 - distance
                if similarity >= similarity_threshold:
                    similar_prompts.append({
                        'prompt': document,
                        'similarity': round(similarity, 4),
                    })
            return similar_prompts[:top_k]
        except Exception as e:
            logger.error(f'Error in ChromaDB search: {e}')
            return []

    def generate_embedding(self, text: str) -> np.ndarray:
        """Generate embedding for given text"""
        embedding = self.model.encode(text)
        return embedding

    def get_collection_stats(self):
        """Get statistics about the ChromaDB collection"""
        try:
            count = self.collection.count()
            return {
                'total_prompts': count,
                'collection_name': self.collection_name
            }
        except Exception as e:
            logger.error(f'Error getting collection stats: {e}')
            return {'total_prompts': 0, 'collection_name': self.collection_name}

    def rebuild_collection_from_database(self, prompts_with_embeddings: List[Tuple]):
        """Rebuild the entire ChromaDB collection from database prompts"""
        try:
            # Delete existing collection
            try:
                self.chroma_client.delete_collection(name=self.collection_name)
            except Exception:
                pass
            
            # Create new collection
            self.collection = self.chroma_client.create_collection(
                name=self.collection_name,
                metadata={'hnsw:space': 'cosine'}
            )
            
            # Prepare data for batch insertion
            embeddings = []
            metadatas = []
            ids = []
            documents = []
            
            for prompt, embedding in prompts_with_embeddings:
                if embedding is not None:
                    if isinstance(embedding, list):
                        embedding = np.array(embedding)
                    
                    embeddings.append(embedding.tolist())
                    metadatas.append({
                        'prompt_id': str(prompt.id),
                        'user_id': str(prompt.user.id),
                        'username': prompt.user.username,
                        'created_at': prompt.created_at.isoformat(),
                        'prompt_text': prompt.prompt[:100] + '...' if len(prompt.prompt) > 100 else prompt.prompt
                    })
                    ids.append(str(prompt.id))
                    documents.append(prompt.prompt)
            
            # Batch add to collection
            if embeddings:
                self.collection.add(
                    embeddings=embeddings,
                    metadatas=metadatas,
                    ids=ids,
                    documents=documents
                )
            
        except Exception as e:
            print(f'Error rebuilding ChromaDB collection: {e}')

