import logging
import httpx
import requests
import uuid

from langgraph.graph import StateGraph, START, END
from langgraph.types import Send
from typing import TypedDict, Annotated
from operator import add

# from a2a.client import A2ACardResolver, ClientFactory, ClientConfig
# from a2a.types import Message, Part, Role, TextPart

from src.agents import classifique_intencao_do_usuario

logger = logging.getLogger(__name__)



# -----------------------------
# STATE DO LANGGRAPH
# -----------------------------
class State(TypedDict):
    query: str
    responses: Annotated[list[str], add]


# -----------------------------
# CHAMADA PARA AGENTE A2A
# -----------------------------
async def request_agent(message: str, agent: str) -> str:

    url = f"http://{agent}:8000/send"
    response = Annotated[list[str], add]
    payload = {"message": message}

    try:
        logger.info(f"Enviando requisição para agente {agent} com mensagem: {message}")
        response = requests.post(url, json=payload)
        response.raise_for_status()

        data = response.json()

        logger.info(f"Resposta recebida do agente {agent}: {data}")

        return data.get("resposta", "Sem resposta do agente")
    
    except Exception as e:
        logger.error(f"Erro ao se comunicar com o agente {agent}: {e}")
        return "Ocorreu um erro ao se comunicar com o agente"
# -----------------------------
# ROUTER
# -----------------------------
def no_de_roteamento(state: State):

    query = state.get("query", "")

    classifications = classifique_intencao_do_usuario(query)

    logger.info(f"Classificação: {classifications}")

    return [
        Send(c["agent"], {"query": c["query"]})
        for c in classifications
    ]


# -----------------------------
# NODE CARTAO
# -----------------------------
async def cartao_credito_node(state: State):

    query = state.get("query", "")

    logger.info("Executando agente CARTAO_CREDITO")

    resposta = await request_agent(
        query,
        "cartao_credito_agent"
    )

    return {"responses": [resposta]}


# -----------------------------
# NODE ABRIR CONTA
# -----------------------------
async def abrir_conta_node(state: State):

    query = state.get("query", "")

    logger.info("Executando agente ABRIR_CONTA")

    resposta = await request_agent(
        query,
        "abrir_conta_agent"
    )

    return {"responses": [resposta]}


# -----------------------------
# BUILD DO GRAFO
# -----------------------------
builder = StateGraph(State)

builder.add_node("cartao_credito", cartao_credito_node)
builder.add_node("abrir_conta", abrir_conta_node)

builder.add_conditional_edges(
    START,
    no_de_roteamento
)

builder.add_edge("cartao_credito", END)
builder.add_edge("abrir_conta", END)

graph = builder.compile()


# -----------------------------
# EXECUTOR DO SUPERVISOR
# -----------------------------
async def executar_supervisor(texto_usuario: str):

    input_state = {
        "query": texto_usuario,
        "responses": []
    }

    result = await graph.ainvoke(input_state)

    respostas = result.get("responses", [])

    if not respostas:
        return (
            "Olá! Posso ajudar com cartão de crédito "
            "ou abertura de conta."
        )

    return "\n\n".join(respostas)