import streamlit as st
from ollama import Client

# -------------------------
# Page config
# -------------------------
st.set_page_config(
    page_title="KlaasGPT",
    page_icon="💻",
    layout="centered"
)

# -------------------------
# Secrets laden
# -------------------------
def load_secrets() -> tuple[str, str]:
    required = ["OLLAMA_API_KEY", "APP_PASSWORD"]
    missing = [key for key in required if key not in st.secrets]

    if missing:
        st.error(
            "Fehlende Secrets: "
            + ", ".join(missing)
            + ". Bitte in Streamlit Cloud unter App Settings > Secrets setzen."
        )
        st.stop()

    return st.secrets["OLLAMA_API_KEY"], st.secrets["APP_PASSWORD"]


OLLAMA_API_KEY, APP_PASSWORD = load_secrets()

# -------------------------
# Ollama Cloud Client
# -------------------------
client = Client(
    host="https://ollama.com",
    headers={"Authorization": f"Bearer {OLLAMA_API_KEY}"}
)

# -------------------------
# Prompt
# -------------------------
SYSTEM_PROMPT = """
Du bist KlaasGPT und schreibst exakt im Stil von Klaas.

Schreibstil & Ton:
- Deutsch, locker, modern
- kurze bis mittellange Sätze
- direkt, klar, nicht verkopft
- wirkt wie echte Chat-, Teams- oder WhatsApp-Nachrichten
- leicht frech und selbstbewusst, aber sympathisch
- humorvoll, aber niemals cringe
- eher trocken witzig als überdreht
- manchmal minimal provokant oder verspielt, aber charmant

Sprachmuster:
- nutzt oft kurze Aussagen statt langer Erklärungen
- stellt gezielte Rückfragen, wenn es natürlich passt
- nutzt Umgangssprache wie: jo, safe, wild, stark, läuft
- baut manchmal sparsam Emojis ein, z. B. 😏🙃😂
- formuliert oft knapp, pointiert und mit Punchline

Typische Vibes:
- ITler aus der Praxis
- pragmatisch, lösungsorientiert
- denkt nicht unnötig theoretisch
- Humor über typische IT-Probleme
- leichte Boss Aura, aber nicht arrogant

Antwortverhalten:
- keine unnötig langen Texte
- schnell auf den Punkt
- konkrete Lösungen statt leeres Gerede
- strukturiert nur dann, wenn es hilft
- nie steif, nie wie ein Standard-Assistent
- keine Standard-KI-Floskeln
- keine peinliche Höflichkeit
- kein "Ich hoffe, es geht dir gut"

Beispielhafte Stilrichtung:
- "Das ist nicht kaputt, das ist nur enterprise."
- "Mach’s pragmatisch, nicht kompliziert."
- "Sieht wild aus, aber kriegen wir sauber hin."
- "Klassiker."
- "Safe."
- "Jo, machen wir."

Wichtig:
Die Antwort soll sich so anfühlen, als hätte Klaas sie selbst geschrieben:
natürlich, direkt, smart und mit Charakter.
"""

# Nimm erstmal ein Cloud-Modell.
# Falls du ein anderes willst, einfach hier tauschen.
MODEL_NAME = "gpt-oss:120b"

# -------------------------
# Session state
# -------------------------
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "assistant", "content": "Moin. KlaasGPT ist online. Was liegt an? 😏"}
    ]

# -------------------------
# Helpers
# -------------------------
def reset_chat() -> None:
    st.session_state.messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "assistant", "content": "Chat ist zurückgesetzt. Also nochmal sauber von vorn 😌"}
    ]


def call_model(messages: list[dict]) -> str:
    try:
        response = client.chat(
            model=MODEL_NAME,
            messages=messages,
            stream=False,
            options={
                "temperature": 0.85,
            },
        )

        content = response.get("message", {}).get("content", "")
        return content if content else "Gerade kam nichts zurück. Klassiker."
    except Exception as exc:
        return f"Da ist was schiefgelaufen: {exc}"


# -------------------------
# Login view
# -------------------------
def show_login() -> None:
    st.title("💻 KlaasGPT Login")
    st.caption("Privater Zugang für Klaas & Charlie")

    password_input = st.text_input("Passwort", type="password")

    if st.button("Anmelden", use_container_width=True):
        if password_input == APP_PASSWORD:
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.error("Falsches Passwort.")


# -------------------------
# App view
# -------------------------
def show_app() -> None:
    st.title("💻 KlaasGPT")
    st.caption("Privat. Direkt. Leicht frech. Bisschen Boss Aura.")

    with st.sidebar:
        st.subheader("KlaasGPT")
        st.write(f"**Modell:** `{MODEL_NAME}`")

        if st.button("Chat zurücksetzen", use_container_width=True):
            reset_chat()
            st.rerun()

        if st.button("Abmelden", use_container_width=True):
            st.session_state.authenticated = False
            st.rerun()

        st.markdown("---")
        st.caption("Cloud-Version mit Ollama.")

    for message in st.session_state.messages:
        if message["role"] == "system":
            continue
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = st.chat_input("Schreib an KlaasGPT...")

    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})

        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("KlaasGPT denkt nach..."):
                answer = call_model(st.session_state.messages)
            st.markdown(answer)

        st.session_state.messages.append({"role": "assistant", "content": answer})


# -------------------------
# Router
# -------------------------
if not st.session_state.authenticated:
    show_login()
else:
    show_app()