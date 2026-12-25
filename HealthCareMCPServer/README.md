# Healthcare Records MCP Server

An [MCP](https://modelcontextprotocol.io) server that lets an AI assistant query a patient database. It runs over Streamable HTTP and stores its data in SQLite. All patients are fictional.

| Tool | Arguments | What it does |
|------|-----------|--------------|
| `patient_risk_summary` | `patient_id` | Scores clinical risk as LOW, MEDIUM or HIGH from chronic diagnoses, active medications and abnormal labs |
| `readmission_insights` | `patient_id`, `as_of_date` (optional, `YYYY-MM-DD`) | Estimates readmission risk as LOW, MODERATE or HIGH |
| `database_schema` | none | Lists tables, columns and row counts |
| `query_database` | `sql_query`, `max_rows` (default 50) | Runs one read-only `SELECT` query |

## Prerequisites

- Python 3.10 or newer (tested on 3.12)
- Git
- Node.js, only if you want to use MCP Inspector

No API keys are needed.

## Setup

### 1. Get the code

```bash
git clone https://github.com/saurabhprocareer-hue/AppliedAI.git
cd AppliedAI/HealthCareMCPServer
```

Run all the remaining commands from the `HealthCareMCPServer` folder.

### 2. Create and activate a virtual environment

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Create the database

The database is not stored in Git, so create it before starting the server:

```bash
python -m healthcare.seed
```

Expected output:

```
Seeded .../HealthCareMCPServer/data/patients.db
  patients     10
  visits       32
  diagnoses    44
  medications  39
  lab_results  48
```

Run the same command again at any time to reset the data. **It deletes every row in these tables first**, including any you added. To change the demo patients, edit `healthcare/sample_data.py` and re-run it.

### 5. Run the tests (optional)

```bash
python -m unittest discover -s tests -v
```

The tests use a temporary database, so they don't touch `data/patients.db`.

### 6. Start the server

```bash
python main.py
```

The server listens at `http://127.0.0.1:8000/mcp`. Leave it running and use a second terminal for the next step. Press `Ctrl+C` to stop it.

## Connect a client

`/mcp` is an MCP endpoint, not a web page, so opening it in a browser won't show anything useful. Use one of these instead.

### MCP Inspector

```bash
npx @modelcontextprotocol/inspector
```

In the page that opens, choose the **Streamable HTTP** transport, enter `http://127.0.0.1:8000/mcp` and connect. The tools can then be run from the **Tools** tab.

### Claude Code

```bash
claude mcp add --transport http healthcare-records http://127.0.0.1:8000/mcp
```

Then ask, for example:

- "What is the clinical risk for patient 4, and why?"
- "How likely was patient 4 to be readmitted as of 2024-12-15?"
- "Which patients have the most emergency visits?"

### Python

Save this as `client.py`, activate the virtual environment in the second terminal, and run `python client.py`:

```python
import asyncio

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


async def main():
    async with streamablehttp_client("http://127.0.0.1:8000/mcp") as (read, write, _):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool("patient_risk_summary", {"patient_id": 4})
            print(result.content[0].text)


asyncio.run(main())
```

The result for patient 4 ends with `"risk_tier": "HIGH"`.

> The sample visits are all from 2024. Pass an `as_of_date` such as `2024-12-15` to `readmission_insights`; otherwise it measures from today and finds no recent visits.

## Configuration

All settings are optional environment variables:

| Variable | Default | Purpose |
|----------|---------|---------|
| `HOST` | `127.0.0.1` | Address the server binds to |
| `PORT` | `8000` | Port the server listens on |
| `HEALTHCARE_DB` | `data/patients.db` | Path to the SQLite file, used by both the seed script and the server |

For example, to use port 9000:

```powershell
# Windows (PowerShell)
$env:PORT = "9000"; python main.py
```

```bash
# macOS / Linux
PORT=9000 python main.py
```

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `patients.db does not exist yet` | Run `python -m healthcare.seed` |
| `No module named 'mcp'` | Activate the virtual environment, then repeat step 3 |
| `No module named healthcare` | Run the command from the `HealthCareMCPServer` folder |
| PowerShell refuses to run `Activate.ps1` | Run `Set-ExecutionPolicy -Scope Process RemoteSigned`, then activate again |
| Port 8000 is already in use | Set `PORT` as shown above, and use the new port in the client URL |

## Project layout

```
HealthCareMCPServer/
├── main.py               # MCP server and tool definitions
├── requirements.txt
├── healthcare/
│   ├── records.py        # queries behind each tool
│   ├── scoring.py        # risk and readmission rules
│   ├── storage.py        # SQLite connection and table definitions
│   ├── sample_data.py    # fictional patients
│   └── seed.py           # builds the database
├── tests/
│   └── test_healthcare.py
└── data/patients.db      # created by the seed step, ignored by Git
```

## Security

This is a demo. The server has no authentication and accepts requests from any web origin, so keep it on `127.0.0.1` and don't load real patient data. The scores are simple illustrative rules, not medical advice.
