import os
from app.agent.calculator import decide
from app.agent.prompts import coverage_prompt

def coverage(state):
    result = state["offer"]
    question = state.get("question", "").strip()
    if not question:
        return {"result": result}
    lines = result["explanation"]
    answer = {**result, "answer": " ".join(lines), "source": "Условия полиса"}
    credentials = os.getenv("GIGACHAT_CREDENTIALS") or os.getenv("GIGACHAT_API_KEY")
    if credentials:
        try:
            from langchain_gigachat.chat_models import GigaChat
            options = {"credentials": credentials, "timeout": 8, "max_tokens": 25}
            if os.getenv("GIGACHAT_CA_BUNDLE_FILE"):
                options["ca_bundle_file"] = os.environ["GIGACHAT_CA_BUNDLE_FILE"]
            selected = {"1": 0, "2": 1, "3": 2}.get(
                GigaChat(**options).invoke(coverage_prompt(question)).content.strip()
            )
            if selected is not None:
                answer.update(answer=lines[selected], source="GigaChat")
        except Exception as exc:
            print(f"GigaChat fallback: {type(exc).__name__}", flush=True)
    return {"result": answer}

def calculate(state):
    return {"result": decide(state["policy"], state["event"], state["happened"], state["damage"])}
