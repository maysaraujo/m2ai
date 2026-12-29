from agent.langchain_client import ask_model
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

prompt = ChatPromptTemplate.from_messages(
  [
    ("system", "{instructions}"),
    MessagesPlaceholder(variable_name="history"),
    ("human", "{message}"),
  ]
)

def create_agent(instructions: str, max_history: int = 20) -> dict:
  return {
    "instructions": instructions,
    "history": [],
    "max_history": max_history,
  }

def rotate_history(agent: dict) -> None:
  max_history = agent["max_history"]
  history = agent["history"]

  if len(history) > max_history:
    history[:] = history[-max_history:]

def converse(agent: dict, message: str) -> str:
  messages = prompt.format_messages(
    instructions=agent["instructions"],
    history=agent["history"],
    message=message,
  )

  answer = ask_model(messages)

  agent["history"].append({"role": "user", "content": message})
  agent["history"].append({"role": "assistant", "content": answer})

  rotate_history(agent)

  return answer
