# agents.py
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableLambda
from langchain.agents import create_agent
from tools import web_search, scrape_url  # your custom tools

# Load environment variables
load_dotenv()

# -----------------------------
# LLM Setup (Mistral via LangChain)
# -----------------------------
from langchain_mistralai import ChatMistralAI

llm = ChatMistralAI(
    model="mistral-large-latest",  # you can change to another available Mistral model
    temperature=0,
)

# -----------------------------
# Search Agent
# -----------------------------
def build_search_agent():
    """
    Agent for web search. Uses RunnableLambda to ensure the tool receives the correct input.
    """
    return RunnableLambda(
        lambda q: web_search.invoke({"query": q})  # must pass field 'query'
    )

# -----------------------------
# Reader Agent
# -----------------------------
def build_reader_agent():
    """
    Agent for scraping URLs. Passes 'url' field to the tool.
    """
    return RunnableLambda(
        lambda url: scrape_url.invoke({"url": url})  # must pass field 'url'
    )

# -----------------------------
# Writer Chain
# -----------------------------
writer_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an expert research writer. Write clear, structured and insightful reports."),
    ("human", """Write a detailed research report on the topic below.

Topic: {topic}

Research Gathered:
{research}

Structure the report as:
- Introduction
- Key Findings (minimum 3 well-explained points)
- Conclusion
- Sources (list all URLs found in the research)

Be detailed, factual and professional."""),
])

writer_chain = writer_prompt | llm | StrOutputParser()

# -----------------------------
# Critic Chain
# -----------------------------
critic_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a sharp and constructive research critic. Be honest and specific."),
    ("human", """Review the research report below and evaluate it strictly.

Report:
{report}

Respond in this exact format:

Score: X/10

Strengths:
- ...
- ...

Areas to Improve:
- ...
- ...

One line verdict:
..."""),
])

critic_chain = critic_prompt | llm | StrOutputParser()