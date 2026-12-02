import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage

from tools import TOOLS

load_dotenv()

if not os.getenv("GROQ_API_KEY"):
    raise SystemExit("Missing GROQ_API_KEY. Copy .env.example to .env and add your key.")

MODEL_NAME = "openai/gpt-oss-20b"
MAX_STEPS = 5  # safety limit so the loop can never run forever

llm = ChatGroq(model=MODEL_NAME, temperature=0)
llm_with_tools = llm.bind_tools(TOOLS)
TOOLS_BY_NAME = {t.name: t for t in TOOLS}

SYSTEM_PROMPT = (
    "You are a helpful real-time information assistant. "
    "You can check current weather for a city and convert currencies. "
    "Always use a tool for weather or exchange-rate questions instead of guessing. "
    "For currency conversions, reply using the 'summary' field from the tool "
    "word for word, and never restate or recalculate a rate yourself. "
    "If a tool returns an error, explain it kindly and suggest how the user can fix "
    "their question. If a question is not about weather or currency, say that you "
    "can only help with those two things."
)


def ask(question: str) -> str:
    messages = [SystemMessage(content=SYSTEM_PROMPT), HumanMessage(content=question)]

    for _ in range(MAX_STEPS):
        try:
            ai_message = llm_with_tools.invoke(messages)
        except Exception as e:
            print(f"   [debug: {type(e).__name__}: {e}]")
            return "Sorry, the AI service had a problem. Please try again."

        messages.append(ai_message)

        # No tool requested -> this is the final answer
        if not ai_message.tool_calls:
            return ai_message.content

        # Run each tool the model asked for and send the results back
        for call in ai_message.tool_calls:
            tool = TOOLS_BY_NAME.get(call["name"])
            if tool is None:
                result = {"error": f"Unknown tool '{call['name']}'."}
            else:
                try:
                    result = tool.invoke(call["args"])
                except Exception as e:
                    result = {"error": f"Tool failed: {type(e).__name__}"}
            print(f"   [tool used: {call['name']} {call['args']}]")
            messages.append(ToolMessage(content=str(result), tool_call_id=call["id"]))

    return "Sorry, I couldn't finish that request. Please try rephrasing it."


if __name__ == "__main__":
    print("Real-Time Information Assistant (type 'quit' to exit)")
    while True:
        question = input("\nYou: ").strip()
        if question.lower() in {"quit", "exit"}:
            break
        if not question:
            continue
        print("Assistant:", ask(question))