from __future__ import annotations

from typing import Any
from langgraph.graph import END, START, StateGraph

from .nodes import (
    aggregate_result_node,
    run_diagnosis_node,
    run_interviewer_node,
    run_planner_node,
)
from .state import OrchestratorState, WorkflowInput, build_initial_state


def build_orchestrator_graph():
    graph_builder = StateGraph(OrchestratorState)
    graph_builder.add_node('interviewer', run_interviewer_node)
    graph_builder.add_node('diagnosis', run_diagnosis_node)
    graph_builder.add_node('planner', run_planner_node)
    graph_builder.add_node('aggregate', aggregate_result_node)

    graph_builder.add_edge(START, 'interviewer')
    graph_builder.add_conditional_edges(
        'interviewer',
        _route_after_interviewer,
        {'diagnosis': 'diagnosis', 'aggregate': 'aggregate'},
    )
    graph_builder.add_conditional_edges(
        'diagnosis',
        _route_after_diagnosis,
        {'planner': 'planner', 'aggregate': 'aggregate'},
    )
    graph_builder.add_edge('planner', 'aggregate')
    graph_builder.add_edge('aggregate', END)
    return graph_builder.compile()


def _route_after_interviewer(state: OrchestratorState) -> str:
    if state.get('failed_node'):
        return 'aggregate'
    return 'diagnosis'


def _route_after_diagnosis(state: OrchestratorState) -> str:
    if state.get('failed_node'):
        return 'aggregate'
    return 'planner'


_COMPILED_GRAPH = build_orchestrator_graph()


def run_orchestrator(payload: WorkflowInput) -> dict[str, Any]:
    initial_state = build_initial_state(payload)
    result_state = _COMPILED_GRAPH.invoke(initial_state)
    return result_state['result']


def get_compiled_graph():
    return _COMPILED_GRAPH

