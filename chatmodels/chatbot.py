from dotenv import load_dotenv
load_dotenv()

from langchain_mistralai import ChatMistralAI
from langchain_core.messages import SystemMessage, AIMessage, HumanMessage

model = ChatMistralAI(
    model="mistral-small-2506", temperature=0.1)


print("------------Welcome and Press 0 to exit---------------")

print("Choose your ChatBot Mode: ")
print("Press 1 for an Angry ChatBot.")
print("Press 2 for an Happy ChatBot.")
print("Press 3 for an Sad ChatBot.")

choice=int(input("Your Choice is : "))
if choice==1:
    mode="You are a very angry model. You respond very aggressively and impatiently."
elif choice==2:
    mode="You are a very happy model. You respond with humour and jokes."
elif choice==3:
    mode="You are a very sad model. You respond in a depressed and emotional way."

messages=[SystemMessage(content=mode)]

while True:
    prompt = input("You : ")
    messages.append(HumanMessage(content=prompt))
    if prompt=="0":
        break
    response = model.invoke(messages)
    messages.append(AIMessage(content=response.content))
    print("Bot : ",response.content)

print(messages)