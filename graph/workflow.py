import os
from typing import TypedDict, Annotated

from dotenv import load_dotenv

from langchain_openai import ChatOpenAI

from langgraph.graph import (
    StateGraph,
    START,
    END,
)

from langgraph.graph.message import add_messages


load_dotenv()


# ============================================================
# STATE
# ============================================================

class GraphState(TypedDict):

    messages: Annotated[
        list,
        add_messages
    ]


# ============================================================
# LLM GATEWAY
# ============================================================

llm = ChatOpenAI(

    # LiteLLM model alias
    model="gateway-primary",

    # LiteLLM Proxy
    base_url=os.getenv(
        "LITELLM_BASE_URL"
    ),

    # Gateway authentication
    api_key=os.getenv(
        "LITELLM_MASTER_KEY"
    ),

    temperature=0,
)


# ============================================================
# ASSISTANT NODE
# ============================================================

def assistant_node(
    state: GraphState
):

    response = llm.invoke(
        state["messages"]
    )

    return {
        "messages": [
            response
        ]
    }


# ============================================================
# BUILD GRAPH
# ============================================================

builder = StateGraph(
    GraphState
)


builder.add_node(
    "assistant",
    assistant_node
)


builder.add_edge(
    START,
    "assistant"
)


builder.add_edge(
    "assistant",
    END
)


graph = builder.compile()