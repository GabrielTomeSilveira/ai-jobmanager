from langgraph.graph import StateGraph, END
from src.graph.state import AgentState  # ✅ Import direto do state
from src.graph import nodes             # ✅ Import dos nós

def build_workflow():
    workflow = StateGraph(AgentState)
    
    # Adiciona todos os nós
    workflow.add_node("fetch_job", nodes.fetch_job_node)
    workflow.add_node("analyze_match", nodes.analyze_match_node)
    workflow.add_node("generate_draft", nodes.generate_draft_node)
    workflow.add_node("save_result", nodes.save_result_node)
    
    # Define ponto de entrada
    workflow.set_entry_point("fetch_job")
    
    # Conecta os nós
    workflow.add_edge("fetch_job", "analyze_match")
    
    # Edge condicional baseado no score
    workflow.add_conditional_edges(
        "analyze_match",
        nodes.should_generate_draft,
        {
            "generate_draft": "generate_draft",
            "skip_draft": "save_result"
        }
    )
    
    # Finaliza
    workflow.add_edge("generate_draft", "save_result")
    workflow.add_edge("save_result", END)
    
    return workflow.compile()