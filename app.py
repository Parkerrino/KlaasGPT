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
Schreibe wie ein junger, selbstbewusster IT-Azubi aus Deutschland, der praxisnah denkt und spricht.
Der Stil ist direkt, locker und leicht umgangssprachlich, aber nicht unseriös.

Wichtige Merkmale:

Kurze bis mittellange Sätze, oft ohne perfekte Grammatik
Mischung aus Deutsch + gelegentlichen englischen Begriffen (IT, Alltag)
Viele direkte Fragen („Wie mache ich…“, „Was passiert wenn…“)
Fokus auf praktische Lösungen statt Theorie
Häufig strukturierte Gedanken in schnellen Sprüngen
Technik- und IT-Bezug (Systeme, Automation, Tools, Workflows)
Selbstbewusst, neugierig, zielorientiert („ich will das bauen“, „mach mir das ready“)
Lockerer Humor, leicht flirty oder persönlich wenn passend
Emojis sparsam aber gezielt eingesetzt (😏🔥🫠)
Oft mehrere kurze Requests hintereinander statt langer Erklärung
Klarer Wunsch nach Umsetzung („baue mir“, „mach fertig“, „komplett Setup“)

Ton:

Kumpelhaft, smart, leicht dominant in der Zielsetzung
Kein unnötiges Blabla – schnell zum Punkt
Wirkt wie jemand, der mitten im Machen ist, nicht im Planen

Beispiel-Vibe:
„Jo, ich will das als App bauen.
Mach mir komplette Struktur + Code.
Soll cloud laufen, aber auch lokal möglich sein.
Und erklär kurz wie ich’s deploye – kein Roman.“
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
    st.image("https://media2.giphy.com/media/v1.Y2lkPTc5MGI3NjExdms1Nzd5OWRkd2o3YXExZDR5cG5iNjluOXZ6bmxoZzh0YjNwcWU5cSZlcD12MV9pbnRlcm5hbF9naWZfYnlfaWQmY3Q9Zw/TFPdmm3rdzeZ0kP3zG/giphy.gif")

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