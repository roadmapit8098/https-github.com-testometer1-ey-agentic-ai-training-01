import os
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain.agents import create_agent
from langchain.tools import tool

# Load environment variables
load_dotenv()
MODEL = os.environ.get("MODEL", "openai/gpt-4o-mini")
model = init_chat_model(MODEL, model_provider="openrouter", temperature=0)

print("=== Meridian Bank Assistant ===\n")

# -------------------------------
# Part A — Prompt-template chain
# -------------------------------
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are Meridian Bank's assistant. Answer in one or two short sentences."),
    ("user", "{question}"),
])
chain = prompt | model | StrOutputParser()

q1 = "What documents do I need for a home loan?"
q2 = "What is a floating interest rate?"

print("Q:", q1)
print("A:", chain.invoke({"question": q1}), "\n")

print("Q:", q2)
print("A:", chain.invoke({"question": q2}), "\n")

# -------------------------------
# Part B — EMI tool + agent
# -------------------------------
@tool
def calculate_emi(principal: float, annual_rate: float, years: int) -> dict:
    """Calculate the monthly EMI for a loan."""
    r = annual_rate / 100 / 12
    n = years * 12
    emi = principal / n if r == 0 else principal * r * (1 + r) ** n / ((1 + r) ** n - 1)
    return {"emi": round(emi, 2)}

agent = create_agent(
    model,
    tools=[calculate_emi],
    system_prompt="You are Meridian Bank's assistant. Use tools for EMI maths.",
)

emi_question = "What is the EMI on a 50 lakh loan at 8.4% for 25 years?"
result = agent.invoke({"messages": [{"role": "user", "content": emi_question}]})
print("Q:", emi_question)
print("A:", result["messages"][-1].content, "\n")

# -------------------------------
# Part C — Personal touch
# Example: add affordability check tool
# -------------------------------
@tool
def check_affordability(monthly_income: float, emi: float) -> dict:
    """Check if EMI is affordable given monthly income."""
    return {"affordable": monthly_income > emi * 2}

agent2 = create_agent(
    model,
    tools=[calculate_emi, check_affordability],
    system_prompt="You are Meridian Bank's assistant. Use tools for EMI maths and affordability check.",
)

afford_question = "If my monthly income is 1 lakh, can I afford a 50 lakh loan at 8.4% for 25 years?"
result2 = agent2.invoke({"messages": [{"role": "user", "content": afford_question}]})
print("Q:", afford_question)
print("A:", result2["messages"][-1].content)

# -------------------------------
# Notes
# -------------------------------
# Part B note: The agent decided when to call the EMI tool, not me.
# Part C note: Added affordability check tool as personal touch.
