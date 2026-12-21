# Wealth Coach: a personal finance agent built with Google ADK

A two-agent personal finance assistant built on Google's Agent Development Kit (ADK).

- **wealth_coach** (root agent) answers money questions and plans savings goals. It reads the user's monthly budget through a Python tool.
- **market_researcher** (sub-agent) uses Google Search to fetch live data such as FD rates, stock prices and financial news. The coach calls it through `AgentTool`.

## Project layout

```
wealth_coach/
├── agent.py                  # root_agent: the coach
├── budget.py                 # fetch_monthly_budget tool (sample data)
├── config.py                 # model name (override with WEALTH_COACH_MODEL)
└── specialists/
    └── market_researcher.py  # web-search sub-agent
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```
GOOGLE_API_KEY=your_api_key_here
```

You can get a key from [Google AI Studio](https://aistudio.google.com/app/apikey).

## Run

From the project root:

```bash
adk web            # chat UI at http://localhost:8000, then pick "wealth_coach"
adk run wealth_coach   # chat in the terminal
```

## Things to try

- "What is a recurring deposit?"
- "Look at my budget and show me how to save ₹15,000 a month."
- "Check today's SBI FD rates. If I put ₹15,000 a month into an FD, will I reach ₹10 lakh in 3 years?"

## Extending it

- Replace the sample data in `budget.py` with a real data source.
- Add more specialists under `specialists/`, for example tax or insurance, and register them in `agent.py`.
