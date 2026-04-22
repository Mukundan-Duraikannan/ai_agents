import asyncio
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_groq import ChatGroq
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.messages import HumanMessage

load_dotenv()

async def main():
    client = MultiServerMCPClient({
        "travel_server": {
            "transport": "streamable_http",
            "url": "https://mcp.kiwi.com"
        }
    })
    tools = await client.get_tools()
    tools = [t for t in tools if t.name == "search-flight"]
    llm = ChatGroq(
        groq_api_key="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",  
        model="llama-3.3-70b-versatile",
        temperature=0
    )

    agent = create_agent(
        llm,
        tools=tools,
        system_prompt="Travel agent. Follow tool schema. No empty fields."
    )

    response = await agent.ainvoke({
        "messages": [HumanMessage(content="Direct flight from Chennai to Madurai on 30/05/2026, economy")]})
    print(response["messages"][-1].content)


if __name__ == "__main__":
    await main()