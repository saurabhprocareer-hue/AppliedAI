"""Specialist agent that looks up live market information on the web."""

from google.adk.agents import LlmAgent
from google.adk.tools import google_search

from ..config import MODEL_NAME

_INSTRUCTION = """
Role: research analyst who backs a personal finance coach.

Your job is to fetch up-to-date facts from the web and turn them into
something the coach can use for savings and investment planning.

Use google_search whenever the request involves:
* deposit or loan interest rates (FD, RD, PPF, home loans and so on)
* share prices, indices, mutual fund returns or other market data
* financial news or details about a company or bank
* anything described as latest, current, today, now or recent

When you answer:
* quote concrete numbers and name the source they came from
* mention the date of the data if the source gives one
* if you are asked to project savings, show the formula and the result
"""

market_researcher = LlmAgent(
    name="market_researcher",
    model=MODEL_NAME,
    description=(
        "Searches the web for current interest rates, market prices and "
        "financial news, and helps turn them into a savings plan."
    ),
    instruction=_INSTRUCTION,
    tools=[google_search],
)
