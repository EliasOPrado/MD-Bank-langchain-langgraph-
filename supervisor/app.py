import logging
from fastapi import FastAPI
from fastapi.responses import JSONResponse

from src.schemas import ChatRequest
from src.services import executar_supervisor 

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()

@app.post("/chat")
async def chat(payload: ChatRequest):
    if not payload.message:
        return JSONResponse(content={"error": "Campo 'message' e obrigatório"}, status_code=400)
    try:
        logger.info(f"Mensagem recebida: {payload.message}")
        resposta = await executar_supervisor(texto_usuario=payload.message)
        logger.info(f"Resposta gerada: {resposta}")
        return JSONResponse(content={"response": resposta})
    except Exception as e:
        logger.error(f"Erro ao processar a mensagem: {e}")
        return JSONResponse(content={"error": "Ocorreu um erro ao processar a mensagem"}, status_code=500)