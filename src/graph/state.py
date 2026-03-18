from typing import TypedDict, List, Optional, Annotated
from langgraph.graph.message import add_messages

class AgentState(TypedDict):
    cv_profile: dict              # Dados do CV parseado
    job_input: str                # URL ou texto da vaga
    current_job: dict             # Dados da vaga atual
    analysis: dict                # Resultado da análise de match
    draft: str                    # Carta de apresentação gerada
    messages: Annotated[List, add_messages]  # Histórico de mensagens
    status: str                   # Status atual do processo