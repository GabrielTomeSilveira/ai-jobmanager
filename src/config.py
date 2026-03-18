import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

class Config:
    # DeepSeek API (opcional)
    DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
    DEEPSEEK_MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
    DEEPSEEK_BASE_URL = "https://api.deepseek.com/v1"
    
    # Ollama (Local - Gratuito)
    OLLAMA_ENABLED = os.getenv("OLLAMA_ENABLED", "true").lower() == "true"
    OLLAMA_BASE_URL = "http://localhost:11434"
    OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
    
    # CV Path
    CV_PATH = os.getenv("CV_PATH", "/home/gabriel/Documentos/Vagas/seu_curriculo.pdf")
    
    # Database
    DB_PATH = os.getenv("DB_PATH", "jobs_database.json")
    
    # Server
    HOST = "127.0.0.1"
    PORT = 8000
    
    @classmethod
    def validate(cls):
        if not cls.OLLAMA_ENABLED and not cls.DEEPSEEK_API_KEY:
            raise ValueError("Configure OLLAMA_ENABLED=true ou DEEPSEEK_API_KEY")
        if not Path(cls.CV_PATH).exists():
            raise ValueError(f"CV não encontrado em: {cls.CV_PATH}")
        return True