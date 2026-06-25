import logging
from dotenv import load_dotenv
import os
from typing import List
from pydantic import BaseModel, Field
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import JsonOutputParser

logger = logging.getLogger(__name__)

load_dotenv()

_llm = ChatOpenAI(
    model="gpt-4o",
    temperature=0.7,
    api_key=os.getenv("OPENAI_API_KEY"),
)

class RouterOutput(BaseModel):
    agents = List[str] = Field(
        description="Lista de agentes relevantes para a pergunta do usuário. "
    )

parser = JsonOutputParser(pydantic_object=RouterOutput)

def classifique_intencao_do_usuario(pergunta: str) -> List[str]:
    logger.info("Classificando intenção do usuário: %s", pergunta)

    prompt = f"""
    Voce e um roteador de agentes de um banco.

    Agentes disponiveis:

    cartao_credito
    abrir_conta

    Uma pergunta pode existir mais de um agente.

    Responda apenas em JSON.

    Pergunta:

    {pergunta}

    {parser.get_format_instructions()}
    """

    resposta = _llm.invoke(prompt)
    resultado = parser.parse(str(resposta.content))

    agentes = resultado["agents"]
    
    logger.info("Agentes classificados: %s", agentes)

    return [
        {
            "query": pergunta,
            "agent": agente,
        }
        for agente in agentes
    ]
