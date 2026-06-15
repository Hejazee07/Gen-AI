from dotenv import load_dotenv
load_dotenv()

from langchain_mistralai import ChatMistralAI
from langchain_core.messages import SystemMessage, AIMessage, HumanMessage

model = ChatMistralAI(
    model="mistral-small-2506", temperature=0.1)

messages=[SystemMessage(content="You are a logical AI")]

print("------------Welcome and Press 0 to exit---------------")

while True:
    prompt = input("You : ")
    messages.append(HumanMessage(content=prompt))
    if prompt=="0":
        break
    response = model.invoke(messages)
    messages.append(AIMessage(content=response.content))
    print("Bot : ",response.content)

print(messages)