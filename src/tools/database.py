import sqlite3
from datetime import datetime
from pathlib import Path
import json
from src.config import Config

class JobDatabase:
    def __init__(self, db_path: str = None):
        self.db_path = db_path or Config.DB_PATH
        if not self.db_path.endswith('.db'):
            self.db_path = self.db_path.replace('.json', '.db')
        self._create_tables()
    
    def _create_tables(self):
        """Cria tabelas se não existirem"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Tabela de vagas analisadas
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS jobs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    company TEXT,
                    url TEXT UNIQUE,
                    description TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Tabela de análises
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS analyses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    job_id INTEGER,
                    score INTEGER,
                    analysis TEXT,
                    recommendation TEXT,
                    missing_skills TEXT,
                    cover_letter TEXT,
                    status TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (job_id) REFERENCES jobs(id)
                )
            ''')
            
            # Tabela de aplicações (para tracking futuro)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS applications (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    job_id INTEGER,
                    status TEXT, -- 'applied', 'interview', 'rejected', 'offered'
                    applied_date TIMESTAMP,
                    notes TEXT,
                    FOREIGN KEY (job_id) REFERENCES jobs(id)
                )
            ''')
            
            conn.commit()
    
    def save_job(self, job_data: dict) -> int:
        """Salva vaga e retorna ID"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Verifica se já existe pela URL
            cursor.execute('SELECT id FROM jobs WHERE url = ?', (job_data.get('url'),))
            existing = cursor.fetchone()
            
            if existing:
                return existing[0]
            
            cursor.execute('''
                INSERT INTO jobs (title, company, url, description)
                VALUES (?, ?, ?, ?)
            ''', (
                job_data.get('title', ''),
                job_data.get('company', ''),
                job_data.get('url', ''),
                job_data.get('description', '')[:5000]  # Limita tamanho
            ))
            
            conn.commit()
            return cursor.lastrowid
    
    def save_analysis(self, job_id: int, analysis_result: dict) -> int:
        """Salva análise da vaga"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO analyses (job_id, score, analysis, recommendation, 
                                     missing_skills, cover_letter, status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                job_id,
                analysis_result.get('score', 0),
                analysis_result.get('analysis', ''),
                analysis_result.get('recommendation', ''),
                json.dumps(analysis_result.get('missing_skills', [])),
                analysis_result.get('draft', ''),
                analysis_result.get('status', '')
            ))
            
            conn.commit()
            return cursor.lastrowid
    
    def get_all_analyses(self, limit: int = 50) -> list:
        """Retorna últimas análises"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT j.title, j.company, j.url, a.score, a.recommendation, 
                       a.created_at, a.cover_letter
                FROM analyses a
                JOIN jobs j ON a.job_id = j.id
                ORDER BY a.created_at DESC
                LIMIT ?
            ''', (limit,))
            
            columns = ['title', 'company', 'url', 'score', 'recommendation', 
                      'created_at', 'cover_letter']
            return [dict(zip(columns, row)) for row in cursor.fetchall()]
    
    def get_stats(self) -> dict:
        """Retorna estatísticas das análises"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Total de vagas
            cursor.execute('SELECT COUNT(*) FROM jobs')
            total_jobs = cursor.fetchone()[0]
            
            # Score médio
            cursor.execute('SELECT AVG(score) FROM analyses')
            avg_score = cursor.fetchone()[0] or 0
            
            # Vagas por recomendação
            cursor.execute('''
                SELECT recommendation, COUNT(*) 
                FROM analyses 
                GROUP BY recommendation
            ''')
            by_recommendation = dict(cursor.fetchall())
            
            # Top empresas
            cursor.execute('''
                SELECT company, COUNT(*) as count 
                FROM jobs 
                GROUP BY company 
                ORDER BY count DESC 
                LIMIT 5
            ''')
            top_companies = cursor.fetchall()
            
            return {
                'total_jobs': total_jobs,
                'avg_score': round(avg_score, 1),
                'by_recommendation': by_recommendation,
                'top_companies': top_companies
            }
    
    def export_to_json(self, output_path: str = 'jobs_export.json'):
        """Exporta dados para JSON (backup)"""
        analyses = self.get_all_analyses(limit=1000)
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(analyses, f, indent=2, ensure_ascii=False)
        return output_path