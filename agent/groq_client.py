import json
import os
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from socket import timeout
from dotenv import load_dotenv

load_dotenv()

API_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = os.getenv("GROQ_MODEL")
API_KEY = os.getenv("GROQ_API_KEY")

if not API_KEY:
  raise ValueError("GROQ_API_KEY não foi configurada no ambiente ou no arquivo .env.")

def ask_model(messages: list[dict[str, str]]) -> str:
  payload = {
    "model": MODEL,
    "messages": messages
  }

  request = Request(
    API_URL,
    data=json.dumps(payload).encode("utf-8"),
    headers={
      "Authorization": f"Bearer {API_KEY}",
      "Content-Type": "application/json",
      "User-Agent": "M2AI-LearningClient/0.1",
    },
    method="POST",
  )

  try:
    with urlopen(request, timeout=30) as response:
      result = json.loads(response.read().decode("utf-8"))
  except HTTPError as error:
    print('Status HTTP:', error.code)
    print("Detalhes:", error.read().decode("utf-8"))
    raise
  except timeout:
    print("A requisição excedeu o limite de 30 segundos.")
    raise
  except URLError as error:
    print("Não foi possível conectar à API:", error.reason)
    raise

  choice = result["choices"][0]
  message = choice["message"]
  usage = result.get("usage", {})

  print("Papel da resposta:", message.get("role", "indisponível"))
  print("Tokens de entrada:", usage.get("prompt_tokens", "indisponível"))
  print("Tokens de resposta:", usage.get("completion_tokens", "indisponível"))
  print("Motivo de encerramento:", choice.get("finish_reason", "indisponível"))

  return message["content"]
