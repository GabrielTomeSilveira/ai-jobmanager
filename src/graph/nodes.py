from src.graph.state import AgentState
from src.tools.llm_client import LLMClient
from src.tools.database import JobDatabase
from src.cv_parser import CVParser
from src.config import Config

# Inicializa os clientes
llm_client = LLMClient()
cv_parser = CVParser(Config.CV_PATH)
db = JobDatabase()  # ✅ Novo: inicializa banco de dados

def fetch_job_node(state: AgentState):
    """Extrai dados da vaga do input (texto ou URL)"""
    print("📥 Processando dados da vaga...")
    
    job_data = {
        "title": "Vaga Extraída",
        "company": "Empresa",
        "description": state['job_input'],
        "url": "linkedin.com/jobs/view/unknown"
    }
    
    return {"current_job": job_data, "status": "job_fetched"}

def analyze_match_node(state: AgentState):
    """Analisa compatibilidade CV x Vaga usando LLM"""
    print("🧠 Analisando compatibilidade com IA...")
    
    cv_text = state['cv_profile'].get('full_content', '')
    job_desc = state['current_job'].get('description', '')
    
    if not cv_text or not job_desc:
        return {
            "analysis": {
                "score": 0,
                "analysis": "Dados insuficientes para análise",
                "missing_skills": [],
                "recommendation": "não aplicar"
            },
            "status": "analysis_failed"
        }
    
    try:
        result = llm_client.analyze_job_match(cv_text, job_desc)
        return {
            "analysis": result,
            "status": "analyzed"
        }
    except Exception as e:
        print(f"❌ Erro na análise: {e}")
        return {
            "analysis": {
                "score": 0,
                "analysis": f"Erro na IA: {str(e)}",
                "missing_skills": [],
                "recommendation": "tentar novamente"
            },
            "status": "analysis_failed"
        }

def should_generate_draft(state: AgentState) -> str:
    """Edge condicional: decide se gera carta baseado no score"""
    score = state.get('analysis', {}).get('score', 0)
    if score >= 70:
        return "generate_draft"
    else:
        return "skip_draft"

def generate_draft_node(state: AgentState):
    """Gera carta de apresentação personalizada (400 caracteres)"""
    print("✍️ Gerando carta de apresentação (LinkedIn Premium)...")
    
    cv_text = state['cv_profile'].get('full_content', '')
    job_desc = state['current_job'].get('description', '')
    company = state['current_job'].get('company', 'Empresa')
    
    try:
        draft = llm_client.generate_cover_letter(cv_text, job_desc, company)
        print(f"📝 Carta gerada: {len(draft)} caracteres")
        return {"draft": draft, "status": "draft_generated"}
    except Exception as e:
        print(f"❌ Erro ao gerar carta: {e}")
        return {"draft": f"Erro ao gerar carta: {str(e)}", "status": "draft_failed"}

def save_result_node(state: AgentState):
    """Salva resultado no banco de dados SQLite"""
    print("💾 Salvando resultado no banco de dados...")
    
    try:
        job_data = state.get('current_job', {})
        analysis_result = {
            **state.get('analysis', {}),
            'draft': state.get('draft', ''),
            'status': state.get('status', '')
        }
        
        # Salva vaga e retorna ID
        job_id = db.save_job(job_data)
        
        # Salva análise vinculada à vaga
        db.save_analysis(job_id, analysis_result)
        
        print(f"✅ Salvo no banco: Job ID={job_id}")
        
        # Log de estatísticas
        stats = db.get_stats()
        print(f"📊 Estatísticas: {stats['total_jobs']} vagas, {stats['avg_score']}% score médio")
        
        return {"status": "saved"}
    except Exception as e:
        print(f"⚠️ Erro ao salvar no banco: {e}")
        return {"status": "save_failed"}