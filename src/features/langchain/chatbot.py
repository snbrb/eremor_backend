from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage,HumanMessage



load_dotenv()

#create a mode object 
model = ChatOpenAI(model="gpt-6-luna")

#list of messages
messages = []
messages.append(SystemMessage("You are software engineer assitant, Keep it short"))

user_message = ''

while True:
    user_message = input("How can i help you today?\n")
    if user_message.strip().lower() == "exit":
        break
    messages.append(HumanMessage(user_message))
    response = model.invoke(messages)
    print(response.content)
    messages.append(response)

print("Good bye from chatbot")