# Streamlit app — strict modular refactor

This package is a structural extraction of the supplied `app(2).py` file.

## Run

Place the original project's unchanged `main.py` and its existing dependency file(s)
next to `app.py`, then run `streamlit run app.py` from this directory. The chatbot
implementation and dependency manifest were not part of the supplied source file,
so they are intentionally not fabricated or modified here.

The voice component HTML is kept in `components/voice_input.py`; at startup it is
written to the project-root `voice_mic_component/index.html`, matching the original
runtime location.

## Refactor scope

Only module boundaries and imports were changed. Function bodies, prompts, CSS,
embedded HTML/JavaScript, widget keys, session-state keys, callbacks, and the main
execution sequence were retained from the supplied source.
