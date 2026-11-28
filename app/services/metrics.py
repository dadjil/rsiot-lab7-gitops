import time
from threading import Lock

_STARTED_AT = time.time()
_lock = Lock()
_counters: dict[tuple[str, tuple[tuple[str, str], ...]], int] = {}
_gauges: dict[tuple[str, tuple[tuple[str, str], ...]], float] = {}


def _key(name: str, labels: dict[str, str]) -> tuple[str, tuple[tuple[str, str], ...]]:
    return name, tuple(sorted(labels.items()))


def inc(name: str, **labels: str) -> None:
    key = _key(name, labels)
    with _lock:
        _counters[key] = _counters.get(key, 0) + 1


def add(name: str, value: float, **labels: str) -> None:
    key = _key(name, labels)
    with _lock:
        _counters[key] = _counters.get(key, 0) + value


def set_gauge(name: str, value: float, **labels: str) -> None:
    key = _key(name, labels)
    with _lock:
        _gauges[key] = value


def _escape(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def _series(name: str, labels: tuple[tuple[str, str], ...], value: float) -> str:
    rendered = ",".join(f'{key}="{_escape(val)}"' for key, val in labels)
    return f"{name}{{{rendered}}} {value}"


def render() -> str:
    with _lock:
        counters = list(_counters.items())
        gauges = list(_gauges.items())

    lines = [
        "# HELP smarthome_uptime_seconds Seconds since the app process started.",
        "# TYPE smarthome_uptime_seconds gauge",
        f"smarthome_uptime_seconds {time.time() - _STARTED_AT:.3f}",
    ]

    for kind, snapshot in (("counter", counters), ("gauge", gauges)):
        grouped: dict[str, list[str]] = {}
        for (name, labels), value in snapshot:
            grouped.setdefault(name, []).append(_series(name, labels, value))
        for name in sorted(grouped):
            lines.append(f"# TYPE {name} {kind}")
            lines.extend(sorted(grouped[name]))

    return "\n".join(lines) + "\n"
