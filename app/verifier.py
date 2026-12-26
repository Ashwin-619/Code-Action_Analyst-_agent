import math
import re

REQUIRED_KEYS = {"summary", "metrics", "assumptions"}
_FLOAT_RE = re.compile(r"-?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:[eE][+-]?\d+)?")


def _extract_floats(text: str) -> list[float]:
    values = []
    for match in _FLOAT_RE.findall(text or ""):
        try:
            num = float(match.replace(",", ""))
        except ValueError:
            continue
        if math.isfinite(num):
            values.append(num)
    return values


def verify_output_dict(final_answer, observations_text: str) -> list[str]:
    if not isinstance(final_answer, dict):
        return ["final_answer must be a dict."]

    errors = []
    missing = REQUIRED_KEYS - set(final_answer.keys())
    if missing:
        errors.append(f"Missing required keys: {sorted(missing)}")

    metrics = final_answer.get("metrics")
    if not isinstance(metrics, dict) or not metrics:
        errors.append("metrics must be a non-empty dict of numeric values.")
        return errors

    observed = _extract_floats(observations_text)
    for name, value in metrics.items():
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            errors.append(f"Metric '{name}' must be numeric, got {type(value).__name__}.")
            continue
        if not math.isfinite(value):
            errors.append(f"Metric '{name}' must be finite, got {value}.")
            continue
        if not any(math.isclose(value, obs, rel_tol=1e-3, abs_tol=1e-2) for obs in observed):
            errors.append(f"Metric '{name}'={value} is not grounded in observations.")

    return errors


def grounding_check(final_answer, memory, *, agent) -> bool:
    observations_text = "\n".join(
        str(step.observations)
        for step in memory.steps
        if getattr(step, "observations", None) is not None
    )
    errors = verify_output_dict(final_answer, observations_text)
    if errors:
        raise ValueError("\n".join(f"- {err}" for err in errors))
    return True
