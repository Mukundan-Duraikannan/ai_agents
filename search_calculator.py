from langchain.tools import tool
from langchain.agents import initialize_agent,AgentType
from langchain_groq import ChatGroq 
from ddgs import DDGS
import os 
from sympy import sympify
import warnings
warnings.filterwarnings("ignore")

key=os.getenv("GROQ_API_KEY")
@tool
def calculator(input: str) -> str:
    """Performs mathematical calculations"""
    return str(sympify(input))

@tool
def search(query: str) -> str:
    """Searches for information"""
    with DDGS() as ddgs:
        results = list(ddgs.text(query, max_results=1))
        return str(results)

llm=ChatGroq(groq_api_key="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",model="llama-3.1-8b-instant",temperature=0)
agent=initialize_agent(tools=[calculator,search],llm=llm,agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,handle_parsing_errors=True,verbose=True,max_iterations=3)
print(agent.run("what is 10 divide by 5"))