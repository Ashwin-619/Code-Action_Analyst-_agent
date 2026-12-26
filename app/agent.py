import os
import time

from dotenv import load_dotenv
from smolagents import CodeAgent, LiteLLMModel

from app.tools import inspect_csv_schema
from app.verifier import grounding_check, verify_output_dict

load_dotenv()

INSTRUCTIONS = (
    "Inspect the CSV with inspect_csv_schema first, then run Python to compute the answer. "
    "Print every metric you plan to report so it appears in tool observations. "
    "Return a dict with keys 'summary' (str), 'metrics' (non-empty dict of finite numbers), "
    "and 'assumptions' (list of str)."
)


def run_analysis(question: str, csv_path: str) -> dict:
    start = time.perf_counter()
    model = LiteLLMModel(
        model_id=os.getenv("LLM_MODEL_ID", "openai/gpt-4o-mini"),
        temperature=0.0,
    )

    with CodeAgent(
        tools=[inspect_csv_schema],
        model=model,
        executor_type=os.getenv("EXECUTOR_TYPE", "e2b"),
        additional_authorized_imports=["pandas", "numpy", "json"],
        max_steps=8,
        planning_interval=2,
        final_answer_checks=[grounding_check],
        instructions=INSTRUCTIONS,
    ) as agent:
        answer = agent.run(
            f"Answer using the CSV at csv_path: {question}",
            additional_args={"csv_path": csv_path},
        )
        observations = "\n".join(
            str(step.observations)
            for step in agent.memory.steps
            if getattr(step, "observations", None) is not None
        )
        errors = verify_output_dict(answer, observations)
        generated_code = agent.memory.return_full_code()
        steps_taken = len(agent.memory.steps)

    latency_ms = int((time.perf_counter() - start) * 1000)
    verified = len(errors) == 0
    return {
        "answer": answer,
        "verified": verified,
        "verifier_errors": errors,
        "status": "verified" if verified else "rejected_ungrounded",
        "generated_code": generated_code,
        "steps_taken": steps_taken,
        "latency_ms": latency_ms,
    }
