from langchain.tools import tool
from langchain.agents import initialize_agent, AgentType
from langchain_groq import ChatGroq
import os
from sympy import sympify

os.environ["GROQ_API_KEY"] = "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"

@tool
def calculator(input: str) -> str:
    """Performs mathematical calculations"""
    return str(sympify(input))

@tool
def search(query: str) -> str:
    """Searches for information"""
    return f"Search result for {query}"

llm = ChatGroq(
    model="llama-3.1-8b-instant",  
    temperature=0
)

agent = initialize_agent(
    tools=[calculator, search],
    llm=llm,
    agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
    handle_parsing_errors=True,
    verbose=True
)

print(agent.run("What is 25 * 4 and AI news?"))