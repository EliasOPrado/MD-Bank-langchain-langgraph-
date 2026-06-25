
from fastapi import FastAPI, Request, HTTPException
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage
from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI
from pydantic import BaseModel
import os

load_dotenv()

_llm = ChatOpenAI(
    model="gpt-4o",
    temperature=0.7,
    api_key=os.getenv("OPENAI_API_KEY"),
)

app = FastAPI()

agente_abertura_conta = create_agent(
    model=_llm,
    tools=[],
    system_prompt="""
    Você é um especialista em abertura de contas do banco MDBank.

    Ajude o cliente a abrir uma conta e explique os tipos disponiveis que sao:
    - Conta siples
    - Conta completa
    """,
)

class AbrirContaRequest(BaseModel):
    message: str

@app.post("/send")
async def consultar(request: AbrirContaRequest):
    mensagem = request.message
    if not mensagem:
        raise HTTPException(status_code=400, detail="Message is required")
    
    try:
        resultado = agente_abertura_conta.invoke(
            {"messages": [HumanMessage(content=mensagem)]}
        )
        mensagem_ia = resultado["messages"][-1]
        return {"resposta": mensagem_ia.content}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    

@app.get("/")
async def health():
    return {"status": "ok"}