from typing import Optional, Dict
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.google import Gemini
from agno.db.sqlite import SqliteDb
from agno.knowledge.knowledge import Knowledge
from agno.knowledge.embedder.fastembed import FastEmbedEmbedder
from agno.vectordb.chroma import ChromaDb
from agno.knowledge.chunking.semantic import SemanticChunking
from agno.knowledge.reader.text_reader import TextReader
import hashlib
from functools import cache
import json
import pathlib

load_dotenv()

class SchemaRAG:
    """RAG system for schema context optimization"""
    def __init__(self, embedder_api_key: str):
        self.embedder_api_key=embedder_api_key
        self.knowledge_base=None
        self._init_rag_pipeline()
    
    @cache
    def _init_rag_pipeline(self):
            self.cache_file = f"./lancedb_data/schema_cache_{hashlib.md5("databse".encode()).hexdigest()}.json"
            self.chroma_db_dir = pathlib.Path("./chroma_db")
            self.vector_db = ChromaDb(collection="vectors",embedder=FastEmbedEmbedder(), path=str(self.chroma_db_dir),persistent_client=True)
            print('Knowledge base formation started ...')
            self.knowledge_base =Knowledge(
                vector_db=self.vector_db,
            max_results=3
            )
            self.knowledge_base.add_content(
                name="Database_Schema",
                include=['*.txt'],
                path="knowledge_base/",
                skip_if_exists=True,
                reader= TextReader(
                    encoding="utf-8"  ,
                    split_on_pages=False,
                    chunk=True,                   
                    chunk_size=400,          
                    chunking_strategy=SemanticChunking(embedder=FastEmbedEmbedder(),chunk_size=100,similarity_threshold=0.5)
                        )          
                )

class QueryCache:
    """Cache for frequent query patterns"""
    
    def __init__(self, cache_file: str = "query_cache.json"):
        self.cache_file = cache_file
        self.cache = self._load_cache()
    
    def _load_cache(self) -> Dict:
        try:
            with open(self.cache_file, 'r') as f:
                return json.load(f)
        except:
            return {}
    
    def _save_cache(self):
        with open(self.cache_file, 'w') as f:
            json.dump(self.cache, f, indent=2)
    
    def _get_key(self, question: str) -> str:
        return hashlib.md5(question.lower().strip().encode()).hexdigest()
    
    def get(self, question: str) -> Optional[str]:
        key = self._get_key(question)
        return self.cache.get(key)
    
    def set(self, question: str, sql_query: str):
        key = self._get_key(question)
        self.cache[key] = sql_query
        self._save_cache()

class TextToSQLAgent:
    def __init__(
        self,
        gemini_api_key: str,
        model_id: str = "gemini-2.0-flash",
        use_cache: bool = True,
        session_db: str = "agent_sessions.db"
    ):
        self.use_cache = use_cache
        self.rag = SchemaRAG(gemini_api_key)
        
        if use_cache:
            self.cache = QueryCache()
        
        base_instructions = [ """
                        You are a PostgreSQL Text-to-SQL expert. Generate only SELECT queries—never INSERT, UPDATE, or DELETE. For non-SELECT requests, respond: 'I can only retrieve data. Please rephrase.'
                        Create syntactically correct, optimized queries with proper JOINs, table aliases, and fully-qualified column names. Default to LIMIT 100 unless specified.
                        Use PostgreSQL-native syntax; interpret time phrases using DATE_TRUNC() and interval arithmetic.
                        Validate queries for missing tables, ambiguous columns, and aggregation errors (e.g., no SUM over MAX/MIN). Avoid JOIN row-multiplication; aggregate in CTEs when needed.
                        Include GROUP BY for all non-aggregated fields. Avoid unnecessary subqueries in next line explain query logic briefly and clearly.
                        For irrelevant questions, respond: 'Please ask about data retrieval using SQL.'
                    
                                                    """
        ]
        self.agent = Agent(
            name="TextToSQLAgent",
            model=Gemini(id=model_id, api_key=gemini_api_key),
            # model=Ollama(id="mistral:latest",host="http://localhost:11434"),
            db=SqliteDb(db_file=session_db,session_table="sessions"),
            add_history_to_context=True,
            add_knowledge_to_context=True,
            markdown=True,
            instructions=base_instructions,
            knowledge=self.rag.knowledge_base,
            search_knowledge=True,
        )
    
    def get_relevant_schema(self, query: str) -> str:
        """Retrieve only relevant schema parts for the query"""
        results = self.rag.knowledge_base.search(query)
        return "\n\n".join([r.content for r in results])
    
    def query(self, question: str, session_id: Optional[str] = None) -> str:
        if self.use_cache:
            cached = self.cache.get(question)
            if cached:
                return f"[Cached] {cached}"
        
        enhanced_question=question
        relevant_schema = self.get_relevant_schema(question)
        enhanced_question = f"{question}\n\nRelevant Schema:\n{relevant_schema}"
        
        response = self.agent.run(input=enhanced_question, session_id=session_id)
        
        if self.use_cache and "SELECT" in response.content.upper():
            self.cache.set(question, response.content)
        
        return response.content
    
    def print_query(self, question: str, session_id: Optional[str] = None):
        print(f"\n{'='*60}\nQ: {question}\n{'='*60}")
        print(self.query(question, session_id))
        print(f"{'='*60}\n")


