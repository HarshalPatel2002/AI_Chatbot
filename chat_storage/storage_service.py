import pickle
from pathlib import Path

STORAGE_DIR = Path(__file__).resolve().parent
HISTORY_FILE = STORAGE_DIR / "history.pkl"


def load_history():
    """Load (chat_threads, chat_titles, thread_histories) from chat_storage/history.pkl."""
    if not HISTORY_FILE.is_file():
        return [], {}, {}
    try:
        with HISTORY_FILE.open("rb") as f:
            data = pickle.load(f)
        if not isinstance(data, dict):
            return [], {}, {}
        chat_threads = list(data.get("chat_threads") or [])
        chat_titles = dict(data.get("chat_titles") or {})
        thread_histories = dict(data.get("thread_histories") or {})
        return chat_threads, chat_titles, thread_histories
    except Exception:
        return [], {}, {}


def save_history(chat_threads, chat_titles, thread_histories):
    """Persist chat_threads, chat_titles, and thread_histories (including bytes/files) atomically."""
    try:
        STORAGE_DIR.mkdir(parents=True, exist_ok=True)
        payload = {
            "chat_threads": list(chat_threads),
            "chat_titles": dict(chat_titles),
            "thread_histories": dict(thread_histories),
        }
        tmp_file = HISTORY_FILE.with_suffix(".pkl.tmp")
        with tmp_file.open("wb") as f:
            pickle.dump(payload, f, protocol=pickle.HIGHEST_PROTOCOL)
        tmp_file.replace(HISTORY_FILE)
    except Exception:
        pass


def delete_thread_from_disk(thread_id, chat_threads, chat_titles, thread_histories):
    """Delete a thread from memory structures and immediately update chat_storage/history.pkl."""
    if thread_id in chat_threads:
        chat_threads.remove(thread_id)
    chat_titles.pop(thread_id, None)
    thread_histories.pop(thread_id, None)
    save_history(chat_threads, chat_titles, thread_histories)
