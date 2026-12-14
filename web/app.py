import json
import os
import requests
import streamlit as st

OLLAMA = os.getenv("OLLAMA_URL", "http://ollama:11434")
MODEL = os.getenv("MODEL", "llama3.2:1b")
SYSTEM_PROMPT = os.getenv(
    "SYSTEM_PROMPT",
    "Tu es un assistant de révision pour étudiants. Réponds toujours en français et de façon concise.",
)

st.title("Mon assistant IA")

if "msgs" not in st.session_state:
    st.session_state.msgs = []

for m in st.session_state.msgs:
    st.chat_message(m["role"]).write(m["content"])

if prompt := st.chat_input("Posez votre question"):
    st.session_state.msgs.append({"role": "user", "content": prompt})
    st.chat_message("user").write(prompt)

    messages = [{"role": "system", "content": SYSTEM_PROMPT}, *st.session_state.msgs]

    with st.chat_message("assistant"):
        try:
            with requests.post(
                f"{OLLAMA}/api/chat",
                json={"model": MODEL, "messages": messages, "stream": True},
                stream=True,
                timeout=300,
            ) as r:
                if r.status_code != 200:
                    try:
                        detail = r.json().get("error", r.text)
                    except ValueError:
                        detail = r.text
                    if r.status_code == 404 or "not found" in detail.lower():
                        st.error(
                            f"Le modèle `{MODEL}` est introuvable sur Ollama ({detail}). "
                            f"Lancez : `docker compose exec ollama ollama pull {MODEL}`"
                        )
                    else:
                        st.error(f"Erreur Ollama (HTTP {r.status_code}) : {detail}")
                else:
                    def token_stream():
                        for line in r.iter_lines():
                            if not line:
                                continue
                            chunk = json.loads(line)
                            if "error" in chunk:
                                raise RuntimeError(chunk["error"])
                            content = chunk.get("message", {}).get("content", "")
                            if content:
                                yield content

                    answer = st.write_stream(token_stream())
                    st.session_state.msgs.append({"role": "assistant", "content": answer})
        except requests.exceptions.ConnectionError:
            st.error(
                f"Impossible de joindre le serveur Ollama à l'adresse `{OLLAMA}`. "
                "Vérifiez qu'il est démarré (`docker compose start ollama`)."
            )
        except requests.exceptions.Timeout:
            st.error("Le serveur Ollama a mis trop de temps à répondre (timeout).")
        except Exception as exc:
            st.error(f"Erreur lors de l'appel à Ollama : {exc}")
