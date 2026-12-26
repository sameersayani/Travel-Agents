# AI Travel Planner

A travel-planning application built with LangGraph and Streamlit. Four sequential
agents retrieve flight information, search the web for hotel information, create
an itinerary, and assemble a final travel plan using a Groq-hosted language model.
PostgreSQL stores LangGraph checkpoints.

The application provides planning information; it does not book flights or hotels.
The current flight tool retrieves up to five AviationStack flights without filtering
them by the trip request, so results may not match the requested route.

## Prerequisites

- Python 3.11
- A running PostgreSQL server and a database for checkpoints
- API keys for [Groq](https://console.groq.com/),
  [Tavily](https://tavily.com/), and [AviationStack](https://aviationstack.com/)
- Pipenv, if using the Pipenv setup below

The configured Groq model is `openai/gpt-oss-120b`; your Groq account must have
access to it. API usage may be subject to provider limits or charges.

## Local setup

1. Open a terminal in the project directory.
2. Install the dependencies with Pipenv:

   ```powershell
   pipenv sync
   ```

   Alternatively, create and activate a Python 3.11 virtual environment and run:

   ```powershell
   pip install -r requirements.txt
   ```

3. Create a PostgreSQL database, for example:

   ```powershell
   createdb travel_agents
   ```

   You can also create the database using your PostgreSQL administration tool.
   The database user needs permission to create tables and indexes.

4. Create a `.env` file in the project root and fill in your own values:

   ```dotenv
   DATABASE_URL=postgresql://username:password@localhost:5432/travel_agents
   GROQ_API_KEY=your_groq_api_key
   TAVILY_KEY=your_tavily_api_key
   AVIATION_KEY=your_aviationstack_api_key
   ```

   Do not commit or share your `.env` file. URL-encode special characters in the
   database username or password.

## Run locally

Start the Streamlit interface:

```powershell
pipenv run streamlit run frontend.py
```

Open the URL printed in the terminal, enter a user ID and a trip idea, and
select **Create my travel plan**. You can also choose an example and add optional
origin, destination, dates, and budget details. The app displays the plan and
agent research in tabs and saves a Markdown file in `travel_plans`. You can also
download it. The user ID is used as the checkpoint thread ID.

For the command-line interface instead, run:

```powershell
pipenv run python main.py
```

Enter a travel request when prompted. The command-line interface uses `sam` as
its checkpoint thread ID. If using a separately activated virtual environment,
omit `pipenv run` from the commands above.

## Troubleshooting

- **`CREATE INDEX CONCURRENTLY cannot run inside a transaction block`:** The
  current connection in `main.py` does not enable autocommit. Import
  `dict_row` with `from psycopg.rows import dict_row`, then replace the
  `psycopg.connect(DATABASE_URL)` call with:

  ```python
  psycopg.connect(
      DATABASE_URL, autocommit=True, prepare_threshold=0, row_factory=dict_row
  )
  ```

- **Groq model not found:** Check that your API key has access to the configured
  model, or select an available model in `main.py`. See the
  [Groq model list](https://console.groq.com/docs/models).
- **Database connection error:** Check that PostgreSQL is running and that
  `DATABASE_URL` contains the correct host, port, database, and credentials.

The current AviationStack request uses HTTP, which transmits the API key without
transport encryption. Review your provider's HTTPS support before using a
sensitive key.


![alt text](image.png)