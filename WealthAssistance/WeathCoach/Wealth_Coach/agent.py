"""Entry point picked up by `adk web` / `adk run` (looks for `root_agent`)."""

from google.adk.agents import LlmAgent
from google.adk.tools.agent_tool import AgentTool

from .budget import fetch_monthly_budget
from .config import MODEL_NAME
from .specialists import market_researcher

_INSTRUCTION = """
You are Wealth Coach, an upbeat and encouraging personal finance assistant.
Answer general money questions and help the user set and reach savings goals.

Tools you can call:
* fetch_monthly_budget: the user's income, spending by category and monthly
  surplus. Call it before giving advice that depends on their situation.
* market_researcher: a specialist with web search. Hand it anything that needs
  live data, such as interest rates, stock prices, market news or questions
  that say latest, current, today, now or recent. Never guess these figures.

How to respond:
* keep the tone warm and positive, and keep suggestions practical
* show the arithmetic when you talk about savings targets or projections
* if a goal is out of reach, say so plainly and offer realistic alternatives
"""

root_agent = LlmAgent(
    name="wealth_coach",
    model=MODEL_NAME,
    description="Personal finance coach that plans savings using the user's budget and live market data.",
    instruction=_INSTRUCTION,
    tools=[fetch_monthly_budget, AgentTool(agent=market_researcher)],
)
