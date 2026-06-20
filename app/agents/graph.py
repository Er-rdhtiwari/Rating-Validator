from langgraph.graph import END, StateGraph

from app.agents.execution_analysis_agent import run_execution_analysis_agent
from app.agents.scoping_agent import run_scoping_agent
from app.agents.scripting_agent import run_scripting_agent
from app.agents.state import WorkflowState
from app.agents.stp_agent import run_stp_agent


def build_workflow_graph():
    graph = StateGraph(WorkflowState)
    graph.add_node("scoping_agent", run_scoping_agent)
    graph.add_node("stp_agent", run_stp_agent)
    graph.add_node("scripting_agent", run_scripting_agent)
    graph.add_node("execution_analysis_agent", run_execution_analysis_agent)

    graph.set_entry_point("scoping_agent")
    graph.add_edge("scoping_agent", "stp_agent")
    graph.add_edge("stp_agent", "scripting_agent")
    graph.add_edge("scripting_agent", "execution_analysis_agent")
    graph.add_edge("execution_analysis_agent", END)
    return graph.compile()
