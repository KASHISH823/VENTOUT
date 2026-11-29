from __future__ import annotations

import hashlib
import os
import sqlite3
import tempfile
import uuid
from datetime import datetime
from pathlib import Path

import streamlit as st

try:
    from faster_whisper import WhisperModel
except ImportError:  # Keep the main app available even if transcription is not installed.
    WhisperModel = None

# ----------------------------
# App paths and configuration
# ----------------------------
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
AUDIO_DIR = DATA_DIR / "audio"
DB_PATH = DATA_DIR / "ventout.db"
DATA_DIR.mkdir(exist_ok=True)
AUDIO_DIR.mkdir(exist_ok=True)

EMOTIONS = [
    "Heartbreak", "Trauma", "Anxiety", "Frustration", "Anger",
    "Loneliness", "Happiness", "Love", "Gossip", "Self-doubt",
    "Fears", "Unspoken Feelings",
]

st.set_page_config(
    page_title="VENTOUT | Your voice, your space",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------
# Simple visual theme
# ----------------------------
st.markdown(
    """
    <style>
      :root {
        --vo-bg: #F4F0E8;
        --vo-surface: #FFFDFA;
        --vo-surface-soft: #ECE5D9;
        --vo-sidebar: #E9E1D5;
        --vo-text: #211D19;
        --vo-muted: #655C53;
        --vo-brown: #6B4F3A;
        --vo-brown-dark: #493629;
        --vo-border: #D7CCBE;
        --vo-focus: #9A775B;
      }
      html, body, [class*="css"] { font-family: Inter, "Segoe UI", Arial, sans-serif; }
      .stApp { background: var(--vo-bg); color: var(--vo-text); }
      [data-testid="stHeader"] { background: rgba(244, 240, 232, .96); }
      [data-testid="stToolbar"] { right: 1rem; }
      .main .block-container { max-width: 1180px; padding-top: 2rem; padding-bottom: 3rem; }
      .stMarkdown, .stText, p, label, li { color: var(--vo-text); }
      h1, h2, h3, h4 { color: var(--vo-text) !important; letter-spacing: -.02em; }
      [data-testid="stCaptionContainer"] p, .muted { color: var(--vo-muted) !important; }

      [data-testid="stSidebar"] { background: var(--vo-sidebar); border-right: 1px solid var(--vo-border); }
      [data-testid="stSidebar"] > div:first-child { background: var(--vo-sidebar); }
      [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
      [data-testid="stSidebar"] label { color: var(--vo-text) !important; }
      [data-testid="stSidebar"] [role="radiogroup"] label { padding: .35rem .45rem; border-radius: 8px; }
      [data-testid="stSidebar"] [role="radiogroup"] label:hover { background: #DED3C5; }

      .hero {
        padding: 1.8rem 1.9rem; border-radius: 18px;
        background: var(--vo-surface); border: 1px solid var(--vo-border);
        border-left: 5px solid var(--vo-brown); margin-bottom: 1.3rem;
        box-shadow: 0 4px 16px rgba(55, 42, 30, .045);
      }
      .hero h1 { color: var(--vo-text) !important; margin-bottom: .35rem; font-size: 2rem; }
      .hero p { color: var(--vo-muted) !important; font-size: 1.02rem; margin-bottom: 0; line-height: 1.6; }
      .muted { color: var(--vo-muted); font-size: .92rem; }

      div.stButton > button, div[data-testid="stForm"] button {
        min-height: 2.65rem; border-radius: 10px; border: 1px solid var(--vo-brown);
        background: var(--vo-brown); color: #FFFFFF; font-weight: 600;
        transition: background .15s ease, border-color .15s ease;
      }
      div.stButton > button:hover, div[data-testid="stForm"] button:hover {
        background: var(--vo-brown-dark); border-color: var(--vo-brown-dark); color: #FFFFFF;
      }
      div.stButton > button:focus, div[data-testid="stForm"] button:focus {
        box-shadow: 0 0 0 3px rgba(154, 119, 91, .25); outline: none;
      }
      button[kind="secondary"] { background: var(--vo-surface) !important; color: var(--vo-brown-dark) !important; }

      div[data-testid="stForm"], [data-testid="stVerticalBlockBorderWrapper"] > div {
        border-color: var(--vo-border) !important; border-radius: 14px;
      }
      [data-baseweb="input"] > div, [data-baseweb="textarea"] > div,
      [data-baseweb="select"] > div {
        background: var(--vo-surface) !important; border-color: var(--vo-border) !important;
        border-radius: 9px !important; color: var(--vo-text) !important;
      }
      [data-baseweb="input"] input, [data-baseweb="textarea"] textarea,
      [data-baseweb="select"] span { color: var(--vo-text) !important; }
      [data-baseweb="input"] > div:focus-within, [data-baseweb="textarea"] > div:focus-within,
      [data-baseweb="select"] > div:focus-within { border-color: var(--vo-focus) !important; box-shadow: 0 0 0 1px var(--vo-focus) !important; }
      [data-testid="stAudioInput"] { background: var(--vo-surface); border: 1px solid var(--vo-border); border-radius: 12px; padding: .75rem; }
      audio { width: 100%; }

      [data-testid="stAlert"] { border-radius: 10px; border: 1px solid var(--vo-border); }
      .small-note { background: #F7F3EC; color: var(--vo-text); padding: .9rem 1rem; border-radius: 11px; border: 1px solid var(--vo-border); line-height: 1.55; }
      hr { border-color: var(--vo-border) !important; }
      a { color: var(--vo-brown-dark) !important; text-decoration: underline; text-underline-offset: 2px; }
      a:hover { color: var(--vo-brown) !important; }
      @media (max-width: 700px) {
        .main .block-container { padding: 1rem 1rem 2rem; }
        .hero { padding: 1.25rem; }
        .hero h1 { font-size: 1.55rem; }
      }
    </style>
    """,
    unsafe_allow_html=True,
)

# ----------------------------
# Database helpers
# ----------------------------
@st.cache_resource(show_spinner=False)
def load_whisper_model(model_size: str):
    """Load a multilingual Whisper model once per app process (CPU, int8)."""
    if WhisperModel is None:
        raise RuntimeError(
            "Speech-to-text is not installed. Run: pip install faster-whisper==1.2.1"
        )
    return WhisperModel(model_size, device="cpu", compute_type="int8")


def transcribe_voice_recording(audio_bytes: bytes, language_choice: str) -> tuple[str, str]:
    """Transcribe a WAV recording and return (transcript, detected_language_code)."""
    language_codes = {
        "Auto-detect (recommended for Hinglish)": None,
        "Hindi": "hi",
        "Bengali": "bn",
        "English": "en",
    }
    if language_choice not in language_codes:
        raise ValueError("Please select a supported transcription language.")

    model_size = os.getenv("VENTOUT_WHISPER_MODEL", "base").strip() or "base"
    model = load_whisper_model(model_size)

    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temporary_audio:
            temporary_audio.write(audio_bytes)
            temp_path = temporary_audio.name

        segments, info = model.transcribe(
            temp_path,
            language=language_codes[language_choice],
            task="transcribe",
            beam_size=5,
            vad_filter=True,
        )
        # faster-whisper returns a generator; iterating it performs transcription.
        transcript = " ".join(segment.text.strip() for segment in segments).strip()
        return transcript, (info.language or "unknown")
    finally:
        if temp_path:
            Path(temp_path).unlink(missing_ok=True)


def get_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(DB_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    return connection


def init_database() -> None:
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS posts (
                id TEXT PRIMARY KEY,
                nickname TEXT NOT NULL,
                emotion TEXT NOT NULL,
                content_type TEXT NOT NULL,
                caption TEXT NOT NULL DEFAULT '',
                audio_path TEXT,
                created_at TEXT NOT NULL,
                likes INTEGER NOT NULL DEFAULT 0,
                reports INTEGER NOT NULL DEFAULT 0
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS comments (
                id TEXT PRIMARY KEY,
                post_id TEXT NOT NULL,
                nickname TEXT NOT NULL,
                body TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY(post_id) REFERENCES posts(id)
            )
            """
        )


def create_post(
    nickname: str,
    emotion: str,
    content_type: str,
    caption: str,
    audio_path: str | None = None,
) -> str:
    post_id = uuid.uuid4().hex[:12]
    with get_connection() as connection:
        connection.execute(
            """INSERT INTO posts
               (id, nickname, emotion, content_type, caption, audio_path, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                post_id, nickname, emotion, content_type, caption,
                audio_path, datetime.now().isoformat(timespec="seconds"),
            ),
        )
    return post_id


def get_posts(emotion: str | None = None) -> list[sqlite3.Row]:
    with get_connection() as connection:
        if emotion and emotion != "All spaces":
            rows = connection.execute(
                "SELECT * FROM posts WHERE emotion = ? ORDER BY created_at DESC",
                (emotion,),
            ).fetchall()
        else:
            rows = connection.execute(
                "SELECT * FROM posts ORDER BY created_at DESC"
            ).fetchall()
    return rows


def add_like(post_id: str) -> None:
    with get_connection() as connection:
        connection.execute("UPDATE posts SET likes = likes + 1 WHERE id = ?", (post_id,))


def add_comment(post_id: str, nickname: str, body: str) -> None:
    with get_connection() as connection:
        connection.execute(
            "INSERT INTO comments (id, post_id, nickname, body, created_at) VALUES (?, ?, ?, ?, ?)",
            (uuid.uuid4().hex[:12], post_id, nickname, body, datetime.now().isoformat(timespec="seconds")),
        )


def get_comments(post_id: str) -> list[sqlite3.Row]:
    with get_connection() as connection:
        return connection.execute(
            "SELECT * FROM comments WHERE post_id = ? ORDER BY created_at ASC", (post_id,)
        ).fetchall()


def report_post(post_id: str) -> None:
    with get_connection() as connection:
        connection.execute("UPDATE posts SET reports = reports + 1 WHERE id = ?", (post_id,))


init_database()

# ----------------------------
# Session identity (demo only)
# ----------------------------
if "nickname" not in st.session_state:
    st.session_state.nickname = f"QuietSoul{uuid.uuid4().hex[:4].upper()}"
if "liked_posts" not in st.session_state:
    st.session_state.liked_posts = set()

# ----------------------------
# Sidebar navigation
# ----------------------------
st.sidebar.markdown("# 🎙️ VENTOUT")
st.sidebar.caption("Your emotions. Your voice. Your space.")
st.sidebar.markdown(f"**Posting as:** {st.session_state.nickname}")
page = st.sidebar.radio(
    "Navigate",
    ["Home", "Vent Now", "Explore", "Creative Corner", "My Profile"],
    label_visibility="collapsed",
)
st.sidebar.markdown("---")
st.sidebar.markdown(
    "<div class='small-note'><b>Prototype privacy note</b><br><span class='muted'>This demo uses nicknames, not verified anonymous accounts. Do not upload highly sensitive personal information. Voice recordings may identify you.</span></div>",
    unsafe_allow_html=True,
)

# ----------------------------
# Reusable feed renderer
# ----------------------------
def render_feed(emotion_filter: str | None = None) -> None:
    posts = get_posts(emotion_filter)
    if not posts:
        st.info("No vents here yet. You could be the first to share.")
        return

    for post in posts:
        with st.container(border=True):
            left, right = st.columns([5, 1])
            with left:
                st.markdown(f"**{post['nickname']}**  ·  {post['emotion']}")
                st.caption(post["created_at"].replace("T", " "))
            with right:
                st.caption("🎙️ Voice" if post["content_type"] == "voice" else "✍️ Text")

            if post["caption"]:
                st.write(post["caption"])

            audio_path = post["audio_path"]
            if audio_path:
                file_path = BASE_DIR / audio_path
                if file_path.exists():
                    st.audio(file_path.read_bytes(), format="audio/wav")
                else:
                    st.warning("The audio file for this demo post is no longer available.")

            action_col1, action_col2, action_col3 = st.columns([1, 1, 3])
            with action_col1:
                already_liked = post["id"] in st.session_state.liked_posts
                if st.button(
                    f"♥ {post['likes']}",
                    key=f"like_{post['id']}",
                    disabled=already_liked,
                ):
                    add_like(post["id"])
                    st.session_state.liked_posts.add(post["id"])
                    st.rerun()
            with action_col2:
                if st.button("Report", key=f"report_{post['id']}"):
                    report_post(post["id"])
                    st.success("Report recorded for moderator review in this prototype.")

            comments = get_comments(post["id"])
            with st.expander(f"Comments ({len(comments)})"):
                for comment in comments:
                    st.markdown(f"**{comment['nickname']}**")
                    st.write(comment["body"])
                with st.form(f"comment_form_{post['id']}", clear_on_submit=True):
                    reply = st.text_input("Write a kind, respectful reply", max_chars=500)
                    submitted = st.form_submit_button("Post reply")
                    if submitted:
                        if reply.strip():
                            add_comment(post["id"], st.session_state.nickname, reply.strip())
                            st.rerun()
                        else:
                            st.warning("Please write a reply before posting.")

# ----------------------------
# Pages
# ----------------------------
if page == "Home":
    st.markdown(
        """
        <div class="hero">
          <h1>Let it out. You don't have to pretend here.</h1>
          <p>A voice-first space to express what is on your mind, using a nickname.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("### Find a space for how you're feeling")
    chosen_emotion = st.selectbox("Choose an emotion space", EMOTIONS, label_visibility="collapsed")
    if st.button("Open this space", use_container_width=True):
        st.session_state.selected_emotion = chosen_emotion
        st.info("Your space is selected. Open Explore in the navigation to see its posts.")
    st.markdown("### Recent community vents")
    render_feed()

elif page == "Vent Now":
    st.markdown("# 🎙️ Vent Now")
    st.write("Choose the feeling you want to share, then record your message.")
    emotion = st.selectbox("Which space does this belong in?", EMOTIONS)
    st.markdown("### Record your voice")
    st.info("Speak naturally. You can listen to the recording before publishing it.")
    recording = st.audio_input("Record your vent", sample_rate=16000, key="vent_recording")

    if recording is not None:
        audio_bytes = recording.getvalue()
        current_audio_hash = hashlib.sha256(audio_bytes).hexdigest()
        if st.session_state.get("vent_audio_hash") != current_audio_hash:
            st.session_state["vent_audio_hash"] = current_audio_hash
            st.session_state["vent_caption"] = ""
            st.session_state["vent_detected_language"] = ""

        st.success("Your recording is ready. Listen before sharing.")
        st.audio(audio_bytes, format="audio/wav")

        st.markdown("### Convert your voice into text (optional)")
        language_choice = st.selectbox(
            "Speech language",
            [
                "Auto-detect (recommended for Hinglish)",
                "Hindi",
                "Bengali",
                "English",
            ],
            help="Choose Auto-detect when you mix Hindi and English. You can edit the transcript before publishing.",
            key="vent_speech_language",
        )
        st.caption(
            "VENTOUT transcribes the recording on this app server. The first use downloads the selected speech model; an internet connection is needed for that initial download."
        )
        if st.button("Transcribe my recording", use_container_width=True):
            if not audio_bytes:
                st.error("The recording is empty. Please record again.")
            else:
                try:
                    with st.spinner("Preparing speech recognition and transcribing your recording..."):
                        transcript, detected_language = transcribe_voice_recording(
                            audio_bytes, language_choice
                        )
                    if transcript:
                        st.session_state["vent_caption"] = transcript
                        st.session_state["vent_detected_language"] = detected_language
                        st.success("Transcription ready. Please review and correct it before publishing.")
                    else:
                        st.warning(
                            "VENTOUT couldn't detect clear speech. Try recording in a quieter place, "
                            "speak a little closer to the microphone, or type your message below."
                        )
                except RuntimeError as exc:
                    st.error(str(exc))
                except Exception as exc:
                    st.error(
                        "Transcription could not be completed. Your original audio is still available. "
                        "Try again or type your message below. Details: " + str(exc)
                    )

        detected_code = st.session_state.get("vent_detected_language", "")
        language_names = {"hi": "Hindi", "bn": "Bengali", "en": "English", "unknown": "Not detected"}
        if detected_code:
            st.caption(f"Detected language: {language_names.get(detected_code, detected_code)}. Please check the transcript yourself.")

        caption = st.text_area(
            "Review or edit your transcript / optional note",
            placeholder="Your transcript will appear here after conversion. You can correct it, or type a note yourself.",
            max_chars=1500,
            key="vent_caption",
        )
        st.warning(
            "Your nickname will be displayed, but your voice may still identify you. "
            "Do not share details you would not want others to hear."
        )
        consent = st.checkbox("I have listened to my recording and want to share it.")
        if st.button("Publish anonymously", type="primary", use_container_width=True):
            if not consent:
                st.error("Please confirm that you reviewed the recording before publishing.")
            elif not audio_bytes:
                st.error("The recording is empty. Please record again.")
            else:
                post_id = uuid.uuid4().hex[:12]
                relative_audio_path = Path("data") / "audio" / f"{post_id}.wav"
                absolute_audio_path = BASE_DIR / relative_audio_path
                absolute_audio_path.write_bytes(audio_bytes)
                create_post(
                    st.session_state.nickname,
                    emotion,
                    "voice",
                    caption.strip(),
                    str(relative_audio_path),
                )
                st.success("Your vent has been shared in the community.")
                st.info("This prototype saves the post locally. Public deployment needs secure user accounts and storage controls.")
                st.audio(audio_bytes, format="audio/wav")

elif page == "Explore":
    st.markdown("# Explore emotion spaces")
    filter_options = ["All spaces"] + EMOTIONS
    previous_selection = st.session_state.get("selected_emotion", "All spaces")
    default_index = filter_options.index(previous_selection) if previous_selection in filter_options else 0
    selected_filter = st.selectbox("Filter by space", filter_options, index=default_index)
    st.session_state.selected_emotion = selected_filter
    render_feed(selected_filter)

elif page == "Creative Corner":
    st.markdown("# ✨ Creative Corner")
    st.write("Share a poem, shayari, short story or written thought.")
    with st.form("creative_post_form", clear_on_submit=True):
        creative_type = st.selectbox("Content type", ["Poetry", "Shayari", "Story", "Prose", "Song note", "Voice diary"])
        creative_text = st.text_area("Your creation", height=180, max_chars=3000)
        submit_creation = st.form_submit_button("Publish creation")
        if submit_creation:
            if creative_text.strip():
                create_post(st.session_state.nickname, creative_type, "text", creative_text.strip())
                st.success("Your creation has been shared.")
                st.rerun()
            else:
                st.warning("Write something before publishing.")
    st.markdown("### Recent creations")
    render_feed()

elif page == "My Profile":
    st.markdown("# Your profile")
    st.write("Your public identity in this prototype is a nickname.")
    new_nickname = st.text_input("Choose your nickname", value=st.session_state.nickname, max_chars=24)
    if st.button("Save nickname"):
        cleaned = "".join(ch for ch in new_nickname.strip() if ch.isalnum() or ch in " _-")
        if cleaned:
            st.session_state.nickname = cleaned
            st.success("Nickname updated for this session.")
            st.rerun()
        else:
            st.error("Enter a nickname using letters or numbers.")
    st.markdown("### Your posts")
    all_posts = get_posts()
    my_posts = [post for post in all_posts if post["nickname"] == st.session_state.nickname]
    if my_posts:
        for post in my_posts:
            with st.container(border=True):
                st.markdown(f"**{post['emotion']}** · {post['created_at'].replace('T', ' ')}")
                if post["caption"]:
                    st.write(post["caption"])
                if post["audio_path"]:
                    file_path = BASE_DIR / post["audio_path"]
                    if file_path.exists():
                        st.audio(file_path.read_bytes(), format="audio/wav")
    else:
        st.info("Your posts will appear here after you publish them.")

st.sidebar.caption("VENTOUT prototype · Demo data is stored locally")
