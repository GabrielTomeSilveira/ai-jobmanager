import streamlit as st
import pandas as pd
import sqlite3
import json
from datetime import datetime
from pathlib import Path
import sys

# Configuração da página (deve ser a PRIMEIRA chamada Streamlit)
st.set_page_config(
    page_title="AI Job Manager - Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Adiciona a raiz do projeto ao path
sys.path.append(str(Path(__file__).parent.parent))

from src.tools.database import JobDatabase

# ============================================
# CSS PERSONALIZADO (Minimalista)
# ============================================
st.markdown("""
<style>
    .metric-card {
        background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
        padding: 20px;
        border-radius: 10px;
        border-left: 4px solid #0073b1;
        margin-bottom: 20px;
    }
    .metric-value {
        font-size: 32px;
        font-weight: bold;
        color: #0073b1;
    }
    .metric-label {
        font-size: 14px;
        color: #666;
        margin-top: 5px;
    }
    .job-card {
        background: white;
        padding: 15px;
        border-radius: 8px;
        border: 1px solid #e0e0e0;
        margin-bottom: 10px;
    }
    .score-high { color: #22c55e; font-weight: bold; }
    .score-medium { color: #f59e0b; font-weight: bold; }
    .score-low { color: #ef4444; font-weight: bold; }
    
    /* Esconde menu do Streamlit */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# ============================================
# CABEÇALHO
# ============================================
st.title("📊 AI Job Manager")
st.markdown("**Dashboard de Acompanhamento de Vagas** | *Ollama + LangGraph + SQLite*")
st.divider()

# ============================================
# CARREGA DADOS
# ============================================
@st.cache_data(ttl=60)  # Cache por 60 segundos
def load_data():
    """Carrega dados do banco de dados"""
    try:
        db = JobDatabase()
        analyses = db.get_all_analyses(limit=100)
        stats = db.get_stats()
        return analyses, stats, True
    except Exception as e:
        st.error(f"Erro ao carregar dados: {e}")
        return [], {}, False

analyses, stats, success = load_data()

# ============================================
# MÉTRICAS PRINCIPAIS
# ============================================
if success and analyses:
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{stats['total_jobs']}</div>
            <div class="metric-label">📋 Vagas Analisadas</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        avg_score = stats['avg_score']
        score_color = "#22c55e" if avg_score >= 80 else "#f59e0b" if avg_score >= 60 else "#ef4444"
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value" style="color: {score_color}">{avg_score}%</div>
            <div class="metric-label">📈 Score Médio</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        apply_count = stats['by_recommendation'].get('aplicar', 0)
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{apply_count}</div>
            <div class="metric-label">✅ Recomendadas</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        companies = len(set(a['company'] for a in analyses if a['company']))
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{companies}</div>
            <div class="metric-label">🏢 Empresas Únicas</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.divider()
    
    # ============================================
    # COLUNA PRINCIPAL + SIDEBAR
    # ============================================
    col_main, col_sidebar = st.columns([2, 1])
    
    with col_main:
        st.subheader("📌 Últimas Vagas Analisadas")
        
        # Cria DataFrame para exibição
        df = pd.DataFrame(analyses)
        
        # Formata score com emoji
        def format_score(score):
            if score >= 80:
                return f"🟢 {score}%"
            elif score >= 60:
                return f"🟡 {score}%"
            else:
                return f"🔴 {score}%"
        
        df['score_display'] = df['score'].apply(format_score)
        
        # Exibe as últimas 10 vagas em formato de cards
        for i, row in df.head(10).iterrows():
            with st.container():
                col1, col2, col3 = st.columns([4, 1, 2])
                
                with col1:
                    st.markdown(f"**{row['title']}**")
                    st.markdown(f"🏢 {row['company']}")
                
                with col2:
                    st.markdown(f"**{row['score_display']}**")
                
                with col3:
                    rec_emoji = "✅" if row['recommendation'] == 'aplicar' else "⚠️"
                    st.markdown(f"{rec_emoji} {row['recommendation']}")
                
                st.divider()
        
        # Botão para ver todas
        if len(analyses) > 10:
            with st.expander(f"Ver todas as {len(analyses)} vagas analisadas"):
                st.dataframe(
                    df[['title', 'company', 'score', 'recommendation', 'created_at']],
                    use_container_width=True,
                    hide_index=True
                )
    
    with col_sidebar:
        st.subheader("🏢 Top Empresas")
        
        if stats['top_companies']:
            for empresa, count in stats['top_companies'][:5]:
                st.markdown(f"- **{empresa}**: {count} vaga(s)")
        else:
            st.info("Nenhuma empresa ainda")
        
        st.divider()
        
        st.subheader("📊 Por Recomendação")
        
        for rec, count in stats['by_recommendation'].items():
            emoji = "✅" if rec == 'aplicar' else "⚠️"
            st.markdown(f"{emoji} **{rec}**: {count}")
        
        st.divider()
        
        # ============================================
        # EXPORTAÇÃO
        # ============================================
        st.subheader("💾 Exportar Dados")
        
        if analyses:
            # Exportar JSON
            json_data = json.dumps(analyses, indent=2, ensure_ascii=False)
            st.download_button(
                label="📄 Baixar JSON",
                data=json_data,
                file_name=f"jobs_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json",
                use_container_width=True
            )
            
            # Exportar CSV
            csv_data = df[['title', 'company', 'score', 'recommendation', 'created_at', 'url']].to_csv(index=False)
            st.download_button(
                label="📊 Baixar CSV",
                data=csv_data,
                file_name=f"jobs_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                use_container_width=True
            )
            
            # Botão para limpar dados (opcional)
            st.divider()
            if st.button("🗑️ Limpar Histórico", use_container_width=True, type="secondary"):
                st.warning("Esta função ainda não está implementada por segurança.")
    
    # ============================================
    # GRÁFICOS (Opcional)
    # ============================================
    st.divider()
    st.subheader("📈 Distribuição de Scores")
    
    if len(analyses) >= 3:
        col1, col2 = st.columns(2)
        
        with col1:
            # Histograma de scores
            score_dist = df['score'].value_counts().sort_index()
            st.bar_chart(score_dist)
        
        with col2:
            # Score por empresa (top 5)
            top5 = df.groupby('company')['score'].mean().nlargest(5)
            st.bar_chart(top5)
    
else:
    st.info("📭 Nenhuma vaga analisada ainda. Use a extensão do Firefox para analisar suas primeiras vagas!")
    
    st.markdown("""
    ### Como começar:
    1. ✅ Certifique-se que o backend está rodando (`python backend/main.py`)
    2. 🦊 Instale a extensão no Firefox
    3. 📋 Abra uma vaga no LinkedIn
    4. 🤖 Clique em "Analisar Vaga"
    5. 📊 Volte aqui para ver os resultados
    """)

# ============================================
# RODAPÉ
# ============================================
st.divider()
st.markdown("""
<div style="text-align: center; color: #666; font-size: 12px;">
    <p>AI Job Manager | Gabriel Tome Silveira | 2026</p>
    <p>Powered by Ollama + LangGraph + Streamlit</p>
</div>
""", unsafe_allow_html=True)