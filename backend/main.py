from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from uvicorn import run
from pathlib import Path
import sys
import json

# ✅ CRUCIAL: Adiciona o diretório raiz ao path para encontrar 'src'
ROOT_DIR = Path(__file__).parent.parent
sys.path.append(str(ROOT_DIR))

from src.graph.workflow import build_workflow
from src.cv_parser import CVParser
from src.config import Config
from src.tools.database import JobDatabase

app = FastAPI(title="AI Job Manager API")

# CORS para permitir a extensão do Firefox
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inicializa o workflow e CV parser
try:
    Config.validate()
    workflow_app = build_workflow()
    cv_parser = CVParser(Config.CV_PATH)
    cv_data = cv_parser.parse_to_dict()
    db = JobDatabase()  # ✅ Inicializa banco de dados
    print(f"✅ CV carregado: {cv_data['name']}")
    print(f"💾 Database: {db.db_path}")
except Exception as e:
    print(f"❌ Erro na inicialização: {e}")
    raise

class JobRequest(BaseModel):
    title: str
    company: str
    description: str
    url: str

class JobResponse(BaseModel):
    status: str
    score: int
    analysis: str
    draft: str
    recommendation: str

@app.get("/health")
async def health_check():
    return {"status": "ok", "cv_loaded": True}

@app.post("/analyze", response_model=JobResponse)
async def analyze_job(job: JobRequest):
    print("\n" + "="*60)
    print(f"📋 NOVA ANÁLISE - {job.company}")
    print(f"📌 Vaga: {job.title}")
    print(f"🔗 URL: {job.url}")
    print("="*60)
    
    try:
        initial_state = {
            "cv_profile": cv_data,
            "job_input": job.description,
            "current_job": {},
            "analysis": {},
            "draft": "",
            "messages": [],
            "status": ""
        }
        
        result = workflow_app.invoke(initial_state)
        
        analysis = result.get('analysis', {})
        
        # 📊 Logs detalhados no terminal
        print("\n" + "="*60)
        print("📊 RESULTADO DA ANÁLISE")
        print("="*60)
        print(f"✅ Status: {result.get('status', 'unknown')}")
        print(f"📈 Score: {analysis.get('score', 0)}%")
        print(f"📝 Análise: {analysis.get('analysis', '')[:500]}...")
        print(f"🎯 Recomendação: {analysis.get('recommendation', '')}")
        print(f"📋 Habilidades faltantes: {analysis.get('missing_skills', [])}")
        print("\n" + "="*60)
        print("✉️ CARTA DE APRESENTAÇÃO")
        print("="*60)
        draft = result.get('draft', '')
        print(f"📏 Caracteres: {len(draft)}")
        print(draft)
        print("="*60 + "\n")
        
        return JobResponse(
            status=result.get('status', 'unknown'),
            score=analysis.get('score', 0),
            analysis=analysis.get('analysis', ''),
            draft=draft,
            recommendation=analysis.get('recommendation', '')
        )
        
    except Exception as e:
        print(f"❌ Erro: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    run(app, host=Config.HOST, port=Config.PORT)