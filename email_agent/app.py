import os
import imaplib
import email
from datetime import datetime
from dotenv import load_dotenv

from langchain.tools import tool
from langchain.agents import create_react_agent, AgentExecutor
from langchain_core.prompts import PromptTemplate
from langchain_groq import ChatGroq

load_dotenv()

EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASS = os.getenv("EMAIL_PASSWORD")

def fetch_emails_by_date(date_str):
    mail = imaplib.IMAP4_SSL("imap.gmail.com")
    mail.login(EMAIL_USER, EMAIL_PASS)
    mail.select("inbox")

    date_obj = datetime.strptime(date_str, "%Y-%m-%d")
    imap_date = date_obj.strftime("%d-%b-%Y")

    result, data = mail.search(None, f'(ON "{imap_date}")')
    email_ids = data[0].split()

    emails = []

    for eid in email_ids[:10]:
        res, msg_data = mail.fetch(eid, "(RFC822)")
        msg = email.message_from_bytes(msg_data[0][1])

        subject = msg.get("subject", "")
        sender = msg.get("from", "")
        date = msg.get("date", "")
        body = ""

        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_type() == "text/plain":
                    body = part.get_payload(decode=True).decode(errors="ignore")
                    break
        else:
            body = msg.get_payload(decode=True).decode(errors="ignore")

        emails.append({
            "subject": subject,
            "from": sender,
            "date": date,
            "body": body[:500]
        })

    mail.logout()
    return emails

@tool
def get_emails_by_date(date: str) -> str:
    """Fetch emails for a given date in YYYY-MM-DD format"""
    try:
        emails = fetch_emails_by_date(date)

        if not emails:
            return "No emails found for that date."
        result = ""
        for i, e in enumerate(emails, 1):
            result += f"""
Email {i}
From: {e['from']}
Subject: {e['subject']}
Date: {e['date']}
Content: {e['body']}
----------------------
"""
        return result

    except Exception as e:
        return f"Error: {str(e)}"

llm = ChatGroq(api_key=os.getenv("GROQ_API_KEY"),model="llama-3.1-8b-instant",temperature=0)
tools = [get_emails_by_date]

prompt = PromptTemplate.from_template("""
You are a strict ReAct agent.

You MUST follow EXACT format:

Thought: reason
Action: tool_name
Action Input: input

OR

Final Answer: result

RULES:
- NEVER output Action and Final Answer together
- NEVER explain anything
- NEVER write code
- ONLY one step per response

TOOLS:
{tools}

Tool names: {tool_names}

Question: {input}

{agent_scratchpad}
""")

agent = create_react_agent(llm, tools, prompt)

agent_executor = AgentExecutor(agent=agent,tools=tools,verbose=True,handle_parsing_errors=True,max_iterations=3)

if __name__ == "__main__":
    while True:
        query = input("You: ")
        response = agent_executor.invoke({"input": query})
        print("\nAgent:", response["output"])