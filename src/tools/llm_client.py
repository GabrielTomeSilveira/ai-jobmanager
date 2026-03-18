import httpx
import json
from src.config import Config

class LLMClient:
    def __init__(self):
        self.use_ollama = Config.OLLAMA_ENABLED
        self.ollama_url = Config.OLLAMA_BASE_URL
        self.ollama_model = Config.OLLAMA_MODEL
        
        if not self.use_ollama:
            self.deepseek_key = Config.DEEPSEEK_API_KEY
            self.deepseek_url = Config.DEEPSEEK_BASE_URL
            self.deepseek_model = Config.DEEPSEEK_MODEL
        
        print(f"🤖 LLM Client inicializado: {'Ollama (Local)' if self.use_ollama else 'DeepSeek (Cloud)'}")
    
    def chat(self, messages: list, temperature: float = 0.7) -> str:
        """Envia mensagem para o LLM (Ollama ou DeepSeek)"""
        if self.use_ollama:
            return self._ollama_chat(messages, temperature)
        else:
            return self._deepseek_chat(messages, temperature)
    
    def _ollama_chat(self, messages: list, temperature: float) -> str:
        """Chat com Ollama local"""
        payload = {
            "model": self.ollama_model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": 2000
            }
        }
        
        try:
            with httpx.Client(timeout=300.0) as client:
                print(f"🔄 Enviando para Ollama ({self.ollama_model})...")
                response = client.post(
                    f"{self.ollama_url}/api/chat",
                    json=payload
                )
                response.raise_for_status()
                data = response.json()
                content = data["message"]["content"]
                print(f"✅ Resposta recebida ({len(content)} caracteres)")
                return content
        except httpx.ConnectError:
            raise Exception("Ollama não está rodando. Execute: ollama serve")
        except httpx.ReadTimeout:
            raise Exception("Ollama demorou muito. Tente um modelo menor (llama3.2:1b).")
        except Exception as e:
            raise Exception(f"Erro no Ollama: {str(e)}")
    
    def _deepseek_chat(self, messages: list, temperature: float) -> str:
        """Chat com DeepSeek API"""
        payload = {
            "model": self.deepseek_model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": 2000
        }
        
        headers = {
            "Authorization": f"Bearer {self.deepseek_key}",
            "Content-Type": "application/json"
        }
        
        try:
            with httpx.Client(timeout=60.0) as client:
                response = client.post(
                    f"{self.deepseek_url}/chat/completions",
                    headers=headers,
                    json=payload
                )
                response.raise_for_status()
                data = response.json()
                return data["choices"][0]["message"]["content"]
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 402:
                raise Exception("DeepSeek: Saldo insuficiente (402). Use Ollama.")
            raise Exception(f"Erro na API DeepSeek: {str(e)}")
        except Exception as e:
            raise Exception(f"Erro na API DeepSeek: {str(e)}")
    
    def analyze_job_match(self, cv_text: str, job_description: str) -> dict:
        """Analisa compatibilidade entre CV e vaga"""
        prompt = f"""
Analise a compatibilidade do CV com a vaga.

CV: {cv_text[:2000]}
Vaga: {job_description[:2000]}

Retorne JSON puro (sem markdown):
{{"score": 85, "analysis": "texto", "missing_skills": [], "recommendation": "aplicar"}}
"""
        
        messages = [{"role": "user", "content": prompt}]
        response = self.chat(messages, temperature=0.3)
        
        try:
            response = response.replace("```json", "").replace("```", "").strip()
            return json.loads(response)
        except:
            return {
                "score": 50,
                "analysis": "Análise concluída com limitações.",
                "missing_skills": [],
                "recommendation": "analisar manualmente"
            }
    
    def generate_cover_letter(self, cv_text: str, job_description: str, company: str) -> str:
        """
        Gera mensagem para LinkedIn Premium (máx 400 caracteres).
        Otimizada com as conquistas reais do CV do Gabriel.
        """
        
        # 🎯 Conquistas extraídas do CV do Gabriel (reais e mensuráveis)
        achievements = """
        PERFIL DO CANDIDATO - GABRIEL TOME SILVEIRA:
        
        FORMAÇÃO:
        - Engenharia Física - Universidade de São Paulo (USP)
        - Lean Six Sigma Yellow Belt
        
        CONQUISTAS NUMÉRICAS:
        - Redução de 90% no lead time (120→20 dias) via dashboards automatizados na Danfoss
        - Pipeline de dados logísticos na Bayer: 5% redução nas emissões de carbono
        - ETL em Python para KPIs do PPAP, eliminando processos manuais
        
        SKILLS TÉCNICAS:
        - Python (Pandas, NumPy, Scikit-learn, ETL)
        - SQL, Power BI, Tableau, Plotly
        - SAP (MB51, Bill of Materials), Salesforce
        - Apache Airflow, Docker, PostgreSQL
        
        IDIOMA: Inglês Avançado
        """
        
        prompt = f"""
        Você é Gabriel, um candidato direto e profissional. Escreva uma MENSAGEM para recrutador no LinkedIn Premium.
        
        ⚠️ REGRA CRÍTICA: MÁXIMO 400 CARACTERES (conte espaços e pontuação!)
        
        INFORMAÇÕES DA VAGA:
        Empresa: {company}
        Descrição: {job_description[:600]}
        
        {achievements}
        
        INSTRUÇÕES DE ESCRITA:
        1. Comece com: "Olá, sou Gabriel, Engenheiro Físico (USP)..."
        2. Escolha 1-2 conquistas NUMÉRICAS mais relevantes para ESTA vaga específica
        3. Mencione 2-3 skills técnicas que aparecem na descrição da vaga
        4. Termine com call-to-action claro (ex: "Topa uma conversa?")
        5. TOM: Direto, profissional, sem formalidade excessiva
        6. NÃO use: "Prezados", "Venho por meio desta", "Gostaria de me candidatar"
        7. Pense como uma mensagem de LinkedIn, não carta formal
        8. ANTES de responder, conte os caracteres e garanta <= 400
        
        EXEMPLO DE ESTRUTURA:
        "Olá, sou Gabriel, Engenheiro Físico (USP)...
        [Conquista numérica relevante]...
        [Skills que combinam com a vaga]...
        [Call-to-action]"
        
        Saída: APENAS o texto da mensagem, sem aspas, sem explicações.
        """
        
        messages = [{"role": "user", "content": prompt}]
        response = self.chat(messages, temperature=0.5)
        
        # Limpeza da resposta
        response = response.strip()
        response = response.replace('"', '').replace("'", '')
        
        # Garante limite de 400 caracteres
        if len(response) > 400:
            # Corta na última palavra completa antes de 400
            response = response[:397].rsplit(' ', 1)[0] + "..."
        
        # Log para debug
        print(f"📝 Carta gerada: {len(response)} caracteres")
        
        return response


# ============================================
# EXEMPLO DE SAÍDA ESPERADA (~380-400 caracteres)
# ============================================
"""
Olá, sou Gabriel, Engenheiro Físico (USP).

Na Danfoss, reduzi 90% no lead time (120→20 dias) criando dashboards automatizados em Python e Power BI. Tenho experiência com ETL, SQL e SAP.

Vi que buscam análise de dados e automação - é exatamente o que faço. Topa uma conversa?

Abraço!
"""
# Total: ~340 caracteres ✅