import streamlit as st
import requests
import time

# ============================================================
# CONFIG
# ============================================================

API_URL = "http://127.0.0.1:8000/ask"

st.set_page_config(
    page_title="Industrial RAG Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================
# ANIMATED UI
# ============================================================

st.html("""
<style>

/* ==========================================================
   GLOBAL
   ========================================================== */

#MainMenu,
footer {
    visibility: hidden;
}

[data-testid="stHeader"] {
    background: transparent !important;
}

.stApp {
    overflow-x: hidden;

    background:
        radial-gradient(
            circle at 15% 15%,
            rgba(86, 61, 255, 0.13),
            transparent 28%
        ),
        radial-gradient(
            circle at 85% 20%,
            rgba(0, 196, 255, 0.09),
            transparent 28%
        ),
        radial-gradient(
            circle at 50% 100%,
            rgba(190, 50, 255, 0.07),
            transparent 30%
        ),
        #070a11;
}


/* ==========================================================
   ANIMATED BACKGROUND
   ========================================================== */

.stApp::before {
    content: "";

    position: fixed;

    width: 600px;
    height: 600px;

    top: -250px;
    left: -200px;

    border-radius: 50%;

    background:
        radial-gradient(
            circle,
            rgba(91, 65, 255, 0.10),
            transparent 70%
        );

    filter: blur(30px);

    animation:
        floatGlow 12s ease-in-out infinite alternate;

    pointer-events: none;

    z-index: 0;
}

.stApp::after {
    content: "";

    position: fixed;

    width: 500px;
    height: 500px;

    right: -180px;
    bottom: -200px;

    border-radius: 50%;

    background:
        radial-gradient(
            circle,
            rgba(0, 174, 255, 0.08),
            transparent 70%
        );

    filter: blur(35px);

    animation:
        floatGlow2 15s ease-in-out infinite alternate;

    pointer-events: none;

    z-index: 0;
}

@keyframes floatGlow {

    0% {
        transform: translate(0, 0) scale(1);
    }

    100% {
        transform: translate(160px, 100px) scale(1.35);
    }
}

@keyframes floatGlow2 {

    0% {
        transform: translate(0, 0) scale(1);
    }

    100% {
        transform: translate(-120px, -100px) scale(1.3);
    }
}


/* ==========================================================
   CONTENT
   ========================================================== */

.block-container {
    max-width: 1250px !important;

    padding-top: 30px !important;
    padding-bottom: 50px !important;

    position: relative;
    z-index: 1;
}


/* ==========================================================
   SIDEBAR
   ========================================================== */

[data-testid="stSidebar"] {

    background:
        linear-gradient(
            180deg,
            #101522,
            #090d16
        ) !important;

    border-right:
        1px solid rgba(255,255,255,0.07);
}

[data-testid="stSidebar"] > div {
    padding: 28px 22px;
}


/* Brand */

.brand {
    display: flex;
    align-items: center;
    gap: 10px;

    animation:
        fadeSlide 0.7s ease-out;
}

.brand-icon {

    width: 40px;
    height: 40px;

    display: flex;
    align-items: center;
    justify-content: center;

    border-radius: 12px;

    background:
        linear-gradient(
            135deg,
            #7145ff,
            #168cff
        );

    box-shadow:
        0 0 20px rgba(100,70,255,0.35);

    animation:
        iconPulse 3s ease-in-out infinite;
}

@keyframes iconPulse {

    0%, 100% {
        box-shadow:
            0 0 18px rgba(100,70,255,0.25);
    }

    50% {
        box-shadow:
            0 0 35px rgba(100,70,255,0.55);
    }
}

.brand-name {

    color: white;

    font-size: 21px;
    font-weight: 800;
}

.brand-description {

    color: #8993a6;

    font-size: 13px;

    line-height: 1.55;

    margin:
        9px 0 24px;
}


/* Status */

.status-card {

    padding: 14px;

    border-radius: 12px;

    background:
        linear-gradient(
            135deg,
            rgba(20,185,130,0.14),
            rgba(20,185,130,0.035)
        );

    border:
        1px solid rgba(40,220,150,0.25);

    margin-bottom: 26px;

    animation:
        fadeSlide 0.8s ease-out;
}

.status-line {

    display: flex;

    align-items: center;

    gap: 9px;

    color: #f0f7f4;

    font-size: 13px;

    font-weight: 700;
}

.status-dot {

    width: 9px;
    height: 9px;

    border-radius: 50%;

    background: #38e6a2;

    box-shadow:
        0 0 8px #38e6a2;

    animation:
        statusPulse 1.8s ease-in-out infinite;
}

@keyframes statusPulse {

    0%, 100% {
        transform: scale(1);

        box-shadow:
            0 0 7px #38e6a2;
    }

    50% {
        transform: scale(1.35);

        box-shadow:
            0 0 20px #38e6a2;
    }
}

.status-small {

    margin-top: 6px;

    margin-left: 18px;

    color: #6ee7b7;

    font-size: 11px;
}


/* Sidebar headings */

.sidebar-heading {

    color: #687389;

    font-size: 10px;

    font-weight: 800;

    letter-spacing: 1.4px;

    text-transform: uppercase;

    margin-top: 24px;
    margin-bottom: 10px;
}

.sidebar-text {

    color: #8993a6;

    font-size: 12px;

    line-height: 1.65;
}


/* Pipeline */

.pipeline {

    display: flex;

    align-items: center;

    gap: 10px;

    padding: 7px 6px;

    color: #c9d0dc;

    font-size: 13px;

    border-radius: 8px;

    transition:
        background .2s ease,
        transform .2s ease,
        color .2s ease;
}

.pipeline:hover {

    background:
        rgba(110,90,255,0.09);

    transform:
        translateX(5px);

    color: white;
}

.pipeline-icon {

    width: 20px;

    text-align: center;
}


/* ==========================================================
   HERO
   ========================================================== */

.hero {

    padding:
        10px 5px 28px;

    animation:
        heroEntrance 0.9s ease-out;
}

@keyframes heroEntrance {

    from {
        opacity: 0;

        transform:
            translateY(20px);
    }

    to {
        opacity: 1;

        transform:
            translateY(0);
    }
}

.hero-title {

    font-size: 46px;

    line-height: 1.05;

    font-weight: 850;

    letter-spacing: -2px;

    background:
        linear-gradient(
            90deg,
            #19d8ff,
            #6878ff,
            #b35fff,
            #ff6bb9,
            #19d8ff
        );

    background-size: 300% 100%;

    -webkit-background-clip: text;

    background-clip: text;

    color: transparent;

    animation:
        gradientMove 7s linear infinite;
}

@keyframes gradientMove {

    0% {
        background-position: 0% 50%;
    }

    100% {
        background-position: 300% 50%;
    }
}

.hero-subtitle {

    margin-top: 10px;

    color: #8d97aa;

    font-size: 15px;

    animation:
        fadeIn 1.2s ease-out;
}


/* ==========================================================
   WELCOME CARD
   ========================================================== */

.welcome {

    position: relative;

    overflow: hidden;

    padding: 28px 30px;

    min-height: 170px;

    border-radius: 20px;

    background:
        radial-gradient(
            circle at 90% 20%,
            rgba(89,70,255,0.24),
            transparent 34%
        ),
        linear-gradient(
            135deg,
            #151b2a,
            #0d121d
        );

    border:
        1px solid rgba(112,126,255,0.18);

    box-shadow:
        0 20px 60px rgba(0,0,0,0.25);

    animation:
        cardEntrance 0.8s ease-out;

    transition:
        transform .3s ease,
        border-color .3s ease,
        box-shadow .3s ease;
}

.welcome:hover {

    transform:
        translateY(-4px);

    border-color:
        rgba(120,100,255,0.42);

    box-shadow:
        0 25px 70px rgba(60,40,180,0.16);
}

@keyframes cardEntrance {

    from {

        opacity: 0;

        transform:
            translateY(25px)
            scale(.98);
    }

    to {

        opacity: 1;

        transform:
            translateY(0)
            scale(1);
    }
}

.welcome-glow {

    position: absolute;

    right: 40px;

    top: -100px;

    width: 220px;

    height: 220px;

    border-radius: 50%;

    background:
        rgba(91,62,255,0.20);

    filter:
        blur(55px);

    animation:
        welcomeGlow 6s ease-in-out infinite alternate;
}

@keyframes welcomeGlow {

    from {
        transform:
            translate(0,0)
            scale(.9);
    }

    to {
        transform:
            translate(-40px,60px)
            scale(1.25);
    }
}

.welcome-title {

    position: relative;

    color: white;

    font-size: 21px;

    font-weight: 750;

    margin-bottom: 10px;
}

.welcome-text {

    position: relative;

    max-width: 620px;

    color: #9ca6b8;

    font-size: 14px;

    line-height: 1.7;
}

.welcome-badge {

    display: inline-block;

    position: relative;

    margin-top: 18px;

    padding: 6px 10px;

    border-radius: 8px;

    color: #aeb8ff;

    background:
        rgba(95,80,255,0.10);

    border:
        1px solid rgba(95,80,255,0.22);

    font-size: 11px;

    animation:
        badgePulse 3s ease-in-out infinite;
}

@keyframes badgePulse {

    0%, 100% {
        box-shadow:
            0 0 0 rgba(110,80,255,0);
    }

    50% {
        box-shadow:
            0 0 22px rgba(110,80,255,0.18);
    }
}


/* ==========================================================
   SECTION
   ========================================================== */

.section-title {

    margin-top: 28px;

    margin-bottom: 12px;

    color: #f0f3f8;

    font-size: 19px;

    font-weight: 750;

    animation:
        fadeSlide .7s ease-out;
}


/* ==========================================================
   SUGGESTION BUTTONS
   ========================================================== */

.stButton > button {

    min-height: 50px !important;

    border-radius: 11px !important;

    border:
        1px solid rgba(120,135,170,0.18) !important;

    background:
        linear-gradient(
            135deg,
            rgba(21,28,43,0.95),
            rgba(13,18,29,0.95)
        ) !important;

    color: #dce3ee !important;

    font-size: 13px !important;

    font-weight: 600 !important;

    transition:
        transform .2s ease,
        border-color .2s ease,
        box-shadow .2s ease,
        background .2s ease;
}

.stButton > button:hover {

    transform:
        translateY(-4px)
        scale(1.01);

    border-color:
        rgba(112,89,255,0.60) !important;

    box-shadow:
        0 10px 35px
        rgba(80,60,255,0.15);

    color: white !important;
}


/* ==========================================================
   CHAT
   ========================================================== */

[data-testid="stChatMessage"] {

    border-radius: 15px !important;

    border:
        1px solid rgba(255,255,255,0.06);

    background:
        rgba(17,23,36,0.72);

    margin-bottom: 10px;

    padding: 15px 18px;

    animation:
        messageIn .45s ease-out;
}

@keyframes messageIn {

    from {

        opacity: 0;

        transform:
            translateY(12px);
    }

    to {

        opacity: 1;

        transform:
            translateY(0);
    }
}


/* ==========================================================
   SOURCE BADGES
   ========================================================== */

.source-title {

    margin-top: 14px;

    margin-bottom: 7px;

    color: #707c91;

    font-size: 10px;

    font-weight: 800;

    letter-spacing: 1px;
}

.source-badge {

    display: inline-block;

    margin-right: 6px;

    padding: 5px 9px;

    border-radius: 7px;

    color: #68d9c0;

    background:
        rgba(40,190,160,0.08);

    border:
        1px solid rgba(40,190,160,0.20);

    font-size: 11px;

    transition:
        transform .2s ease,
        box-shadow .2s ease;
}

.source-badge:hover {

    transform:
        translateY(-2px);

    box-shadow:
        0 5px 20px
        rgba(40,190,160,0.12);
}


/* ==========================================================
   CHAT INPUT
   ========================================================== */

[data-testid="stChatInput"] {

    padding-bottom: 20px;

    animation:
        inputGlow 4s ease-in-out infinite;
}

[data-testid="stChatInput"] textarea {

    background:
        #131825 !important;

    border:
        1px solid rgba(120,135,170,0.20) !important;

    border-radius:
        14px !important;

    color:
        white !important;
}

[data-testid="stChatInput"] textarea:focus {

    border-color:
        rgba(112,89,255,0.65) !important;

    box-shadow:
        0 0 0 1px rgba(112,89,255,0.20),
        0 0 30px rgba(75,55,255,0.12);
}

@keyframes inputGlow {

    0%, 100% {
        filter:
            drop-shadow(
                0 0 0 rgba(100,80,255,0)
            );
    }

    50% {
        filter:
            drop-shadow(
                0 0 12px rgba(100,80,255,0.08)
            );
    }
}


/* ==========================================================
   FOOTER
   ========================================================== */

.app-footer {

    text-align: center;

    margin-top: 30px;

    color: #4d586b;

    font-size: 11px;

    animation:
        fadeIn 2s ease-out;
}


/* ==========================================================
   KEYFRAMES
   ========================================================== */

@keyframes fadeIn {

    from {
        opacity: 0;
    }

    to {
        opacity: 1;
    }
}

@keyframes fadeSlide {

    from {

        opacity: 0;

        transform:
            translateX(-12px);
    }

    to {

        opacity: 1;

        transform:
            translateX(0);
    }
}


/* ==========================================================
   MOBILE
   ========================================================== */

@media (max-width: 800px) {

    .hero-title {
        font-size: 34px;
    }

    .block-container {

        padding-left: 1rem !important;

        padding-right: 1rem !important;
    }

}

</style>
""")


# ============================================================
# SESSION STATE
# ============================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "selected_question" not in st.session_state:
    st.session_state.selected_question = None


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.html("""
    <div class="brand">

        <div class="brand-icon">
            🤖
        </div>

        <div class="brand-name">
            Industrial RAG
        </div>

    </div>

    <div class="brand-description">
        AI-powered question answering over industrial
        technical documentation.
    </div>

    <div class="status-card">

        <div class="status-line">

            <div class="status-dot"></div>

            RAG system ready

        </div>

        <div class="status-small">
            All systems operational
        </div>

    </div>

    <div class="sidebar-heading">
        About
    </div>

    <div class="sidebar-text">
        This assistant retrieves relevant sections from
        the ABB IRC5 technical manual and uses a local
        language model to generate grounded answers.
    </div>

    <div class="sidebar-heading">
        Pipeline
    </div>

    <div class="pipeline">
        <div class="pipeline-icon">📄</div>
        PDF Documents
    </div>

    <div class="pipeline">
        <div class="pipeline-icon">✂️</div>
        Chunking
    </div>

    <div class="pipeline">
        <div class="pipeline-icon">🧬</div>
        Embeddings
    </div>

    <div class="pipeline">
        <div class="pipeline-icon">🔎</div>
        FAISS Retrieval
    </div>

    <div class="pipeline">
        <div class="pipeline-icon">⭐</div>
        Reranking
    </div>

    <div class="pipeline">
        <div class="pipeline-icon">🤖</div>
        Qwen LLM
    </div>

    <div class="pipeline">
        <div class="pipeline-icon">✓</div>
        Answer Generation
    </div>
    """)

    st.divider()

    if st.button(
        "🗑️  Clear conversation",
        use_container_width=True,
    ):

        st.session_state.messages = []

        st.rerun()


# ============================================================
# HERO
# ============================================================

st.html("""
<div class="hero">

    <div class="hero-title">
        Industrial RAG Assistant
    </div>

    <div class="hero-subtitle">
        Ask questions about the ABB IRC5 industrial robot manual.
    </div>

</div>
""")


# ============================================================
# WELCOME
# ============================================================

if not st.session_state.messages:

    st.html("""
    <div class="welcome">

        <div class="welcome-glow"></div>

        <div class="welcome-title">
            👋 Welcome
        </div>

        <div class="welcome-text">
            Ask a technical question and the assistant will
            search the indexed documentation before generating
            a grounded answer.
        </div>

        <div class="welcome-badge">
            🔎 Retrieval-Augmented Generation
        </div>

    </div>
    """)


# ============================================================
# SUGGESTED QUESTIONS
# ============================================================

if not st.session_state.messages:

    st.html("""
    <div class="section-title">
        ✨ Try asking
    </div>
    """)

    questions = [

        "What is a protective stop?",

        "What is an emergency stop?",

        "What is stop category 0?",

        "What is stop category 1?",

        "How is protective stop different from emergency stop?"

    ]

    col1, col2 = st.columns(2)

    for i, question in enumerate(questions):

        with col1 if i % 2 == 0 else col2:

            if st.button(
                question,
                key=f"suggestion_{i}",
                use_container_width=True,
            ):

                st.session_state.selected_question = question

                st.rerun()


# ============================================================
# CHAT HISTORY
# ============================================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(
            message["content"]
        )

        sources = message.get(
            "sources",
            []
        )

        if sources:

            st.html("""
            <div class="source-title">
                SOURCES
            </div>
            """)

            badges = ""

            for source in sources:

                if isinstance(source, dict):

                    page = (
                        source.get("page")
                        or source.get("pdf_page")
                        or source.get("source")
                        or str(source)
                    )

                else:

                    page = source

                badges += f"""
                <span class="source-badge">
                    📄 Page {page}
                </span>
                """

            st.html(badges)


# ============================================================
# INPUT
# ============================================================

typed_question = st.chat_input(
    "Ask a question about the ABB IRC5 manual..."
)

selected_question = (
    st.session_state.selected_question
)

st.session_state.selected_question = None

question = (
    selected_question
    or typed_question
)


# ============================================================
# ASK RAG
# ============================================================

if question:

    question = question.strip()

    if not question:

        st.stop()


    # --------------------------------------------------------
    # USER
    # --------------------------------------------------------

    st.session_state.messages.append(
        {
            "role": "user",
            "content": question,
        }
    )

    with st.chat_message("user"):

        st.markdown(question)


    # --------------------------------------------------------
    # ASSISTANT
    # --------------------------------------------------------

    with st.chat_message("assistant"):

        with st.spinner(
            "🔎 Searching documentation..."
        ):

            try:

                response = requests.post(

                    API_URL,

                    json={
                        "question": question
                    },

                    timeout=300,
                )

                response.raise_for_status()

                data = response.json()

                answer = data.get(
                    "answer",
                    "No answer was returned."
                )

                sources = data.get(
                    "sources",
                    []
                )


                # Small delay makes the UI feel less abrupt
                time.sleep(0.15)


                st.markdown(answer)


                # ------------------------------------------------
                # SOURCES
                # ------------------------------------------------

                if sources:

                    st.html("""
                    <div class="source-title">
                        SOURCES
                    </div>
                    """)

                    badges = ""

                    for source in sources:

                        if isinstance(source, dict):

                            page = (
                                source.get("page")
                                or source.get("pdf_page")
                                or source.get("source")
                                or str(source)
                            )

                        else:

                            page = source

                        badges += f"""
                        <span class="source-badge">
                            📄 Page {page}
                        </span>
                        """

                    st.html(badges)


                # ------------------------------------------------
                # SAVE
                # ------------------------------------------------

                st.session_state.messages.append(
                    {
                        "role": "assistant",

                        "content": answer,

                        "sources": sources,
                    }
                )


            except requests.exceptions.ConnectionError:

                error = (
                    "⚠️ Unable to connect to the RAG server.\n\n"

                    "Make sure FastAPI is running:\n\n"

                    "`uvicorn backend.api:app --reload`"
                )

                st.error(error)

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": error,
                    }
                )


            except requests.exceptions.Timeout:

                error = (
                    "⏳ The request timed out. "
                    "The local language model may still be processing."
                )

                st.error(error)

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": error,
                    }
                )


            except requests.exceptions.HTTPError as error:

                message = (
                    f"❌ FastAPI error: `{error}`"
                )

                st.error(message)

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": message,
                    }
                )


            except Exception as error:

                message = (
                    f"❌ Unexpected error: `{error}`"
                )

                st.error(message)

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": message,
                    }
                )


# ============================================================
# FOOTER
# ============================================================

st.html("""
<div class="app-footer">

    Industrial RAG Assistant
    · FAISS
    · Hugging Face
    · Qwen

</div>
""")