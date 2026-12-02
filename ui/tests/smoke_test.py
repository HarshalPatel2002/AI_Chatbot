"""Stubbed smoke test for module imports, component path, and app startup flow."""
import contextlib
import pathlib
import runpy
import sys
import types

st = types.ModuleType('streamlit')
st.__path__ = []
st.session_state = {}
st.sidebar = types.SimpleNamespace(markdown=lambda *a, **k: None, button=lambda *a, **k: False, container=lambda **k: contextlib.nullcontext(), columns=lambda spec, **k: [contextlib.nullcontext() for _ in (spec if isinstance(spec, list) else range(spec))])
st.set_page_config = lambda *a, **k: None
st.markdown = lambda *a, **k: None
st.button = lambda *a, **k: False
st.chat_input = lambda *a, **k: None
st.download_button = lambda label, data, file_name, mime, key, on_click=None: None
st.dialog = lambda *a, **k: (lambda fn: fn)
st.rerun = lambda: None
st.toast = lambda *a, **k: None
st.chat_message = lambda *a, **k: contextlib.nullcontext()
st.image = lambda *a, **k: None
st.text_input = lambda *a, **k: ''
st.warning = lambda *a, **k: None
st.empty = lambda: types.SimpleNamespace(markdown=lambda *a, **k: None, empty=lambda: None)
sys.modules['streamlit'] = st

components_pkg = types.ModuleType('streamlit.components'); components_pkg.__path__ = []
v1 = types.ModuleType('streamlit.components.v1')
v1.declare_component = lambda *a, **k: (lambda **kwargs: None)
sys.modules['streamlit.components'] = components_pkg
sys.modules['streamlit.components.v1'] = v1

lc_pkg = types.ModuleType('langchain_core'); lc_pkg.__path__ = []
messages = types.ModuleType('langchain_core.messages')
class AIMessage: pass
class HumanMessage:
    def __init__(self, content=None, additional_kwargs=None):
        self.content, self.additional_kwargs = content, additional_kwargs or {}
messages.AIMessage, messages.HumanMessage = AIMessage, HumanMessage
sys.modules['langchain_core'] = lc_pkg
sys.modules['langchain_core.messages'] = messages
main = types.ModuleType('main'); main.chatbot = object(); sys.modules['main'] = main

ui_root = pathlib.Path(__file__).resolve().parent.parent
project_root = ui_root.parent
sys.path.insert(0, str(project_root))
import chat_storage
import chat_storage.storage_service
import ui.config.constants
import ui.utils.helpers
import ui.state.chat_state
import ui.services.file_service
import ui.services.chat_service
import ui.services.message_service
import ui.styles.custom_css
import ui.components.chat_display
import ui.components.login
import ui.components.sidebar
import ui.components.voice_input

component_file = ui_root / 'voice_mic_component' / 'index.html'
assert component_file.is_file()
assert component_file.read_text(encoding='utf-8') == ui.components.voice_input.VOICE_MIC_HTML
runpy.run_path(str(project_root / 'appui.py'), run_name='__main__')
assert st.session_state['is_generating'] is False
assert 'thread_id' in st.session_state and 'message_history' in st.session_state
print('IMPORT GRAPH: PASS')
print('VOICE COMPONENT PATH + CONTENT: PASS')
print('APP INITIAL EMPTY-CHAT FLOW (stubbed dependencies): PASS')

# Verify round-trip save/load/delete in chat_storage/history.pkl
chat_storage.save_history(['t1'], {'t1': 'Hello'}, {'t1': [{'role': 'user', 'content': 'Hi', 'attachments': [{'bytes': b'123'}]}]})
t, titles, hist = chat_storage.load_history()
assert t == ['t1'] and titles == {'t1': 'Hello'} and hist['t1'][0]['attachments'][0]['bytes'] == b'123'
chat_storage.delete_thread_from_disk('t1', t, titles, hist)
t2, _, _ = chat_storage.load_history()
assert t2 == []
if chat_storage.HISTORY_FILE.exists():
    chat_storage.HISTORY_FILE.unlink()
print('PERSISTENT CHAT STORAGE ROUND-TRIP: PASS')
