from threading import Lock

_lock = Lock()
_runs = {}


def set_run(run_id, data):
    with _lock:
        _runs[run_id] = data


def update_run(run_id, **kwargs):
    with _lock:
        if run_id in _runs:
            _runs[run_id].update(kwargs)


def get_run(run_id):
    with _lock:
        item = _runs.get(run_id)
        return dict(item) if item else None


def list_runs():
    with _lock:
        return [dict(item) for item in sorted(_runs.values(), key=lambda x: x.get("created_at", ""), reverse=True)]
