from agent.agent import converse, create_agent

m2ai = create_agent(
  instructions="Você é o M² AI. Responda em português brasileiro.",
)

first_answer = converse(m2ai, "Estou avaliando uma mesa para a sala.")
print("M² AI:", first_answer)

second_answer = converse(m2ai, "Quais medidas você precisa?")
print("M² AI:", second_answer)
