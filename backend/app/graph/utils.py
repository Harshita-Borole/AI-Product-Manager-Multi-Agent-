from pydantic import BaseModel


def serialize_state(state: dict) -> dict:
    out = {}
    for key, value in state.items():
        out[key] = _serialize_value(value)
    return out


def _serialize_value(value):
    if isinstance(value, BaseModel):
        return value.model_dump(mode="json")
    if isinstance(value, list):
        return [_serialize_value(v) for v in value]
    if isinstance(value, dict):
        return {k: _serialize_value(v) for k, v in value.items()}
    return value
