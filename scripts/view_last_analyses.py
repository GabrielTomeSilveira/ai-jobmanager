#!/usr/bin/env python3
"""
Script para visualizar as últimas 5 análises de vagas.
Future: Será substituído por um dashboard web automático.
"""

import sys
from pathlib import Path
from datetime import datetime

# Adiciona a raiz ao path
sys.path.append(str(Path(__file__).parent.parent))

from src.tools.database import JobDatabase

def format_score(score: int) -> str:
    """Formata score com emoji"""
    if score >= 80:
        return f"🟢 {score}%"
    elif score >= 60:
        return f"🟡 {score}%"
    else:
        return f"🔴 {score}%"

def format_date(date_str: str) -> str:
    """Formata data para formato legível"""
    try:
        dt = datetime.fromisoformat(date_str)
        return dt.strftime("%d/%m %H:%M")
    except:
        return date_str

def main():
    db = JobDatabase()
    
    # Cabeçalho
    print("\n" + "="*70)
    print("📊 AI JOB MANAGER - ÚLTIMAS ANÁLISES")
    print("="*70)
    
    # Estatísticas
    stats = db.get_stats()
    print(f"\n📈 RESUMO:")
    print(f"   Total de vagas analisadas: {stats['total_jobs']}")
    print(f"   Score médio: {stats['avg_score']}%")
    print(f"   Recomendações: {stats['by_recommendation']}")
    
    # Últimas 5 análises
    print("\n" + "="*70)
    print("📌 ÚLTIMAS 5 ANÁLISES")
    print("="*70)
    
    analyses = db.get_all_analyses(limit=5)
    
    if not analyses:
        print("\n⚠️  Nenhuma análise encontrada. Faça sua primeira análise no LinkedIn!")
        return
    
    for i, a in enumerate(analyses, 1):
        score_emoji = format_score(a['score'])
        date_formatted = format_date(a['created_at'])
        
        print(f"\n{i}. {a['title']}")
        print(f"   🏢 Empresa: {a['company']}")
        print(f"   📊 Score: {score_emoji}")
        print(f"   🎯 Recomendação: {a['recommendation']}")
        print(f"   📅 Data: {date_formatted}")
        print(f"   🔗 URL: {a['url'][:60]}...")
        
        # Mostra carta se existir
        if a.get('cover_letter') and len(a['cover_letter']) > 10:
            carta_preview = a['cover_letter'][:150].replace('\n', ' ')
            print(f"   ✉️ Carta: {carta_preview}...")
    
    print("\n" + "="*70)
    print("💡 Dica: Use 'python scripts/export_dashboard.py' para gerar HTML")
    print("="*70 + "\n")

if __name__ == "__main__":
    main()