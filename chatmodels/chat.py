from dotenv import load_dotenv
load_dotenv()

from langchain_groq import ChatGroq

model = ChatGroq(
    model="llama-3.3-70b-versatile", temperature=0
)
prompt = input("You : ")
response = model.invoke(prompt)
print("Bot : ",response.content)