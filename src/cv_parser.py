from pathlib import Path
from pypdf import PdfReader
import re

class CVParser:
    def __init__(self, cv_path: str):
        self.cv_path = Path(cv_path)
        if not self.cv_path.exists():
            raise FileNotFoundError(f"CV não encontrado: {self.cv_path}")
    
    def extract_text(self) -> str:
        """Extrai todo o texto do PDF"""
        reader = PdfReader(self.cv_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text.strip()
    
    def parse_to_dict(self) -> dict:
        """Extrai informações estruturadas do CV"""
        text = self.extract_text()
        
        # Extrações básicas com regex (pode melhorar com LLM depois)
        name = self._extract_name(text)
        skills = self._extract_skills(text)
        experience = self._extract_experience(text)
        
        return {
            "raw_text": text,
            "name": name,
            "skills": skills,
            "experience": experience,
            "full_content": text
        }
    
    def _extract_name(self, text: str) -> str:
        """Tenta extrair o nome (primeira linha geralmente)"""
        lines = text.split('\n')
        return lines[0].strip() if lines else "Nome não encontrado"
    
    def _extract_skills(self, text: str) -> list:
        """Extrai habilidades - procura por palavras-chave comuns"""
        common_skills = [
            "Python", "JavaScript", "Java", "SQL", "AWS", "Docker",
            "Kubernetes", "React", "Node", "LangChain", "LangGraph",
            "Machine Learning", "AI", "Git", "Linux", "API"
        ]
        found_skills = []
        text_lower = text.lower()
        for skill in common_skills:
            if skill.lower() in text_lower:
                found_skills.append(skill)
        return found_skills
    
    def _extract_experience(self, text: str) -> str:
        """Extrai seção de experiência (simplificado)"""
        # Pega um resumo das primeiras 500 palavras após "Experiência"
        markers = ["Experiência", "Experience", "Histórico", "Profissional"]
        for marker in markers:
            if marker.lower() in text.lower():
                idx = text.lower().find(marker.lower())
                return text[idx:idx+500].strip()
        return text[:500].strip()