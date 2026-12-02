# Real-Time Information Assistant

A LangChain assistant that answers plain-language questions about the **current weather** and **currency exchange rates** by calling two public APIs.

## How it works
1. You ask a question in plain language.
2. The language model picks the right tool (weather or currency).
3. The tool calls a public API and returns current data.
4. The assistant replies with a clear answer.

## Features
- Two API integrations: Open-Meteo (weather) and ExchangeRate-API (currency)
- LangChain tool definitions in `tools.py`
- Handles invalid cities, invalid currencies, timeouts and unavailable APIs
- API keys kept out of the source code (loaded from `.env`)

## Setup
1. Clone the repo and open the folder.
2. Create and activate a virtual environment (Windows PowerShell):
   ```
   python -m venv venv
   venv\Scripts\activate
   ```
3. Install the dependencies:
   ```
   pip install -r requirements.txt
   ```
4. Get a free API key from https://console.groq.com
5. Create a file named `.env` (copy `.env.example`) and add your key:
   ```
   GROQ_API_KEY=your_key_here
   ```
   Never commit `.env`. It is listed in `.gitignore`.

## Usage
```
python app.py
```
Then ask questions such as:
- What's the weather in Kano?
- How much is 100 USD in Naira?
- Is it warmer in Lagos or London right now?

Type `quit` to exit.

To test the two tools without the AI model:
```
python tools.py
```

## Files
- `app.py` - the assistant (model and tool-calling loop)
- `tools.py` - the two API functions and their LangChain tool definitions
- `requirements.txt` - dependencies
- `.env.example` - example of the key file (no real key)
- `test_results.md` - sample questions and responses, plus error-handling tests
- `NOTES.md` - API limitations and risks

## Notes
- The AI model (`openai/gpt-oss-20b` on Groq) can be renamed or retired by the provider. If you get a "model not found" error, change `MODEL_NAME` in `app.py` to a current model from your Groq console.
- See `NOTES.md` for known limitations.

## Author
(your name)