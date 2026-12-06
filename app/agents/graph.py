
from typing import Literal

from langgraph.graph import StateGraph, START, END

from app.agents.state import AgentState

from app.agents.nodes import (
    planner_node,
    executor_node,
    verification_node,
    response_node
)


MAX_RETRIES = 1


# Conditional routing after planning

def route_after_planner(
    state: AgentState
) -> Literal["executor", "response"]:

    if state.get("status") == "supported":

        return "executor"

    return "response"


# Conditional routing after execution

def route_after_executor(
    state: AgentState
) -> Literal["verification", "retry", "response"]:

    if state.get("status") == "executed":

        return "verification"

    if (
        state.get("retryable") is True
        and state.get("retry_count", 0) < MAX_RETRIES
    ):

        return "retry"

    return "response"


# Retry node

def retry_node(state: AgentState) -> dict:

    retry_count = state.get("retry_count", 0) + 1

    print(
        f"[RETRY] Retrying execution "
        f"({retry_count}/{MAX_RETRIES})"
    )

    return {
        "retry_count": retry_count,
        "status": "supported",
        "analysis_result": None,
        "validation_passed": False,
        "retryable": False,
        "error": None
    }


# Build the graph

def build_graph():

    workflow = StateGraph(AgentState)

    # Register nodes

    workflow.add_node("planner", planner_node)

    workflow.add_node("executor", executor_node)

    workflow.add_node("verification", verification_node)

    workflow.add_node("response", response_node)

    workflow.add_node("retry", retry_node)


    # Entry point

    workflow.add_edge(START, "planner")


    # Planner conditional routing

    workflow.add_conditional_edges(
        "planner",
        route_after_planner,
        {
            "executor": "executor",
            "response": "response"
        }
    )


    # Executor conditional routing

    workflow.add_conditional_edges(
        "executor",
        route_after_executor,
        {
            "verification": "verification",
            "retry": "retry",
            "response": "response"
        }
    )


    # Retry execution

    workflow.add_edge("retry", "executor")


    # Verification to response

    workflow.add_edge("verification", "response")


    # Termination

    workflow.add_edge("response", END)


    return workflow.compile()


# Compile the graph once

financial_agent = build_graph()
