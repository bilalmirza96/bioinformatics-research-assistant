"""Match a registered scalar to a JSON source. Never infer rounding or choose a row."""
import json
import re
from decimal import Decimal, InvalidOperation

from bra_split_audit import unique_object


def reject_constant(value):
    raise ValueError(f"nonfinite JSON constant {value}")


def match(path, key, value):
    if path.suffix.lower() != ".json":
        return "manual"
    try:
        with path.open(encoding="utf8") as stream:
            obj = json.load(stream, object_pairs_hook=unique_object, parse_constant=reject_constant, parse_float=Decimal, parse_int=Decimal)
        if key is not None and not isinstance(key, str):
            return "invalid"
        if key:
            if not key.startswith("/") and isinstance(obj, dict) and key in obj:
                obj = obj[key]
            elif key.startswith("/"):
                for token in key[1:].split("/"):
                    if re.search("~(?![01])", token):
                        return "invalid"
                    token = token.replace("~1", "/").replace("~0", "~")
                    if isinstance(obj, list) and token.isascii() and token.isdecimal() and str(int(token)) == token:
                        obj = obj[int(token)]
                    elif isinstance(obj, dict):
                        obj = obj[token]
                    else:
                        return "missing"
            else:
                return "missing"
        if isinstance(obj, (dict, list)):
            return "manual"
        if obj is None or value is None or isinstance(value, (dict, list)):
            return "invalid"
        if isinstance(obj, bool) or isinstance(value, bool):
            return "matched" if obj is value or (isinstance(obj, bool) and value == json.dumps(obj)) else "mismatch"
        if isinstance(obj, str) and isinstance(value, str) and obj == value and obj.strip():
            return "matched"
        for item in (obj, value):
            if isinstance(item, str) and not re.fullmatch(r"-?(?:0|[1-9][0-9]*)(?:[.][0-9]+)?(?:[Ee][+-]?[0-9]+)?", item):
                return "mismatch"
        try:
            a, b = Decimal(str(obj)), Decimal(str(value))
        except InvalidOperation:
            return "mismatch"
        return "matched" if a.is_finite() and a == b else "mismatch"
    except (KeyError, IndexError):
        return "missing"
    except (ValueError, RecursionError, OSError, InvalidOperation):
        return "invalid"
