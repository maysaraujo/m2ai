import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

MODEL = os.getenv("GROQ_MODEL")

if not MODEL:
  raise ValueError("GROQ_MODEL não foi configurado no ambiente ou no arquivo .env.")

model = ChatGroq(model=MODEL)

def ask_model(messages: list[dict[str, str]]) -> str:
  response = model.invoke(messages)
  return response.content
