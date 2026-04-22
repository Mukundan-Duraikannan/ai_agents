from dotenv import load_dotenv
from langchain.agents import create_agent 
from langchain.messages import HumanMessage

load_dotenv()
question=HumanMessage(content="How up to date is your training knowledge?")
response=agent.invoke({"messages":[question]})
print(response['messages'][-1].content)