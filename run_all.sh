#!/bin/bash
echo "🚀 Iniciando AI Job Manager..."

# Backend em background
python backend/main.py &
BACKEND_PID=$!

# Aguarda backend iniciar
sleep 3

# Dashboard
streamlit run dashboard/app.py --server.port 8502

# Limpa processos ao sair
kill $BACKEND_PID