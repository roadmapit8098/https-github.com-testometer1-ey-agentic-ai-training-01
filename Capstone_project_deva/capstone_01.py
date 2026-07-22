import os
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.messages import SystemMessage, HumanMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain.tools import tool
from langchain.agents import create_agent

# Load environment variables
load_dotenv()
MODEL = os.environ.get("MODEL", "openai/gpt-4o-mini")

# Initialize model
model = init_chat_model(MODEL, model_provider="openrouter", temperature=0)

# -------------------------------
# Task 1 — Simple model call
# -------------------------------
print("\n--- Task 1 ---")
response = model.invoke([
    SystemMessage(content="You are a friendly banking assistant. Answer in one short sentence."),
    HumanMessage(content="What is a floating interest rate?")
])
print("Bot:", response.content)

# -------------------------------
# Task 2 — Prompt template + chain
# -------------------------------
print("\n--- Task 2 ---")
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are Meridian Bank's assistant. Answer in one sentence."),
    ("user", "Explain '{term}' to a first-time customer."),
])
chain = prompt | model | StrOutputParser()

ans1 = chain.invoke({"term": "EMI"})
ans2 = chain.invoke({"term": "CIBIL score"})
print("EMI ->", ans1)
print("CIBIL score ->", ans2)

# -------------------------------
# Task 3 — Agent with one tool
# -------------------------------
print("\n--- Task 3 ---")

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

result = agent.invoke({"messages": [
    {"role": "user", "content": "What's the EMI on a 50 lakh loan at 8.4% over 25 years?"}
]})
print(result["messages"][-1].content)

# -------------------------------
# Task 4 — BONUS: Embedding
# -------------------------------
print("\n--- Task 4 (Bonus) ---")
from langchain_openai import OpenAIEmbeddings
from pydantic import SecretStr

embeddings = OpenAIEmbeddings(
    model="openai/text-embedding-3-small",
    base_url="https://openrouter.ai/api/v1",
    api_key=SecretStr(os.environ["OPENROUTER_API_KEY"]),
    check_embedding_ctx_length=False,
)
vec = embeddings.embed_query("home loan eligibility")
print("vector length:", len(vec))

# -------------------------------
# Notes
# -------------------------------
# Task 3 note: The agent decided when to call the tool, not me.
# Task 4 note: An embedding is a numeric vector that represents text meaning for search or similarity.
