"""Streamlit UI for the Legal and Government Document Simplifier."""
import streamlit as st

from entities import extract_entities, key_clauses
from extract import extract_text
from rag import DocQA
from summarize import readability, simplify_summary


st.set_page_config(
    page_title="LegalEase | Document Simplifier",
    page_icon="⚖",
    layout="wide",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@700;800&display=swap');

    :root {
        --ink: #17233c;
        --muted: #667085;
        --primary: #6558d9;
        --primary-dark: #4f46bc;
        --blue: #3b82f6;
        --mint: #35b89c;
        --amber: #f59e0b;
        --surface: #ffffff;
        --line: #e7eaf2;
    }

    html, body, [class*="css"] { font-family: "DM Sans", sans-serif; }
    .stApp {
        background:
            radial-gradient(circle at 92% 4%, rgba(101, 88, 217, 0.12), transparent 18rem),
            radial-gradient(circle at 8% 92%, rgba(53, 184, 156, 0.10), transparent 20rem),
            #f7f8fc;
        color: var(--ink);
    }
    [data-testid="stSidebar"] {
        background: rgba(255, 255, 255, 0.96) !important;
        border-right: 1px solid var(--line);
        box-shadow: 12px 0 32px rgba(41, 48, 78, 0.04);
    }
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span {
        color: var(--ink) !important;
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
        color: var(--ink);
    }
    [data-testid="stSidebar"] textarea,
    [data-testid="stSidebar"] input {
        background: #ffffff !important;
        color: var(--ink) !important;
        border: 1px solid var(--line) !important;
    }
    [data-testid="stSidebar"] > div:first-child { padding-top: 2rem; }
    [data-testid="stToolbar"] { visibility: hidden; }
    .block-container { max-width: 1180px; padding: 2.2rem 3.5rem 4rem; }

    .brand {
        display: flex; align-items: center; gap: 10px;
        font-family: "Manrope", sans-serif; font-size: 1.05rem;
        font-weight: 800; color: var(--ink); margin-bottom: 1.8rem;
    }
    .brand-mark {
        width: 38px; height: 38px; border-radius: 12px;
        display: grid; place-items: center; color: white;
        background: linear-gradient(135deg, #6558d9, #8a7cf0);
        box-shadow: 0 8px 20px rgba(101, 88, 217, 0.25);
        font-size: 1.1rem;
    }
    .hero {
        position: relative; overflow: hidden;
        border-radius: 24px; padding: 2.3rem 2.6rem;
        background: linear-gradient(125deg, #6558d9 0%, #7d70df 58%, #36b7ad 145%);
        color: white; margin-bottom: 1.4rem;
        box-shadow: 0 18px 40px rgba(79, 70, 188, 0.18);
    }
    .hero:after {
        content: ""; position: absolute; width: 210px; height: 210px;
        right: -65px; top: -95px; border-radius: 50%;
        border: 34px solid rgba(255,255,255,0.08);
    }
    .hero h1 {
        font-family: "Manrope", sans-serif; font-size: clamp(2rem, 4vw, 3.2rem);
        line-height: 1.05; margin: 0 0 0.7rem; letter-spacing: -0.045em;
    }
    .hero p { color: rgba(255,255,255,0.82); font-size: 1.05rem; margin: 0; }

    .card {
        background: var(--surface); border: 1px solid var(--line);
        border-radius: 18px; padding: 1.35rem 1.45rem;
        box-shadow: 0 8px 28px rgba(45, 53, 92, 0.055);
        height: 100%;
    }
    .card-accent {
        border-top: 3px solid var(--mint);
    }
    .card h3 {
        font-family: "Manrope", sans-serif; color: var(--ink);
        font-size: 1.05rem; margin: 0 0 0.75rem;
    }

    [data-testid="stTabs"] { margin-top: 0.25rem; }
    [data-baseweb="tab-list"] {
        gap: 8px; background: white; border: 1px solid var(--line);
        border-radius: 14px; padding: 6px;
        box-shadow: 0 5px 18px rgba(45,53,92,0.04);
    }
    [data-baseweb="tab"] {
        height: 46px; border-radius: 9px; color: var(--muted);
        font-weight: 700; padding: 0 18px;
    }
    [data-baseweb="tab"][aria-selected="true"] {
        background: #efedff; color: var(--primary-dark);
    }
    [data-testid="stTabContent"] {
        background: white; border: 1px solid var(--line);
        border-radius: 18px; margin-top: 12px; padding: 1.5rem;
        box-shadow: 0 8px 28px rgba(45,53,92,0.055);
    }

    [data-testid="stMetric"] {
        background: white; border: 1px solid var(--line);
        border-radius: 16px; padding: 1.1rem;
        box-shadow: 0 5px 18px rgba(45,53,92,0.04);
    }
    [data-testid="stMetricLabel"] { color: var(--muted); font-weight: 600; }
    [data-testid="stMetricValue"] { color: var(--primary-dark); }

    .stButton > button {
        border-radius: 10px; height: 46px; font-weight: 700;
        border: 1px solid var(--line);
    }
    [data-testid="stSidebar"] .stButton > button[kind="primary"],
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, var(--primary), #7d70df);
        border: none; color: white;
        box-shadow: 0 10px 22px rgba(101,88,217,0.22);
    }
    [data-testid="stFileUploader"] section {
        background: #fafaff; border: 1.5px dashed #bbb5eb;
        border-radius: 14px;
    }
    [data-testid="stFileUploaderDropzone"] button {
        background: linear-gradient(135deg, var(--primary), #7d70df) !important;
        border: 0 !important;
        color: #ffffff !important;
        box-shadow: 0 5px 14px rgba(101, 88, 217, 0.2);
    }
    [data-testid="stFileUploaderDropzone"] button * {
        color: #ffffff !important;
    }
    .st-key-clear_workspace button {
        background: #fff1f2 !important;
        border: 1px solid #fecdd3 !important;
        color: #be123c !important;
        box-shadow: none !important;
    }
    .st-key-clear_workspace button:hover {
        background: #ffe4e6 !important;
        border-color: #fda4af !important;
        color: #9f1239 !important;
    }
    .st-key-clear_workspace button * {
        color: inherit !important;
    }
    .stTextArea textarea, .stTextInput input {
        border-radius: 10px; border-color: var(--line);
    }
    [data-testid="stAlert"] { border-radius: 12px; }

    .entity {
        display: inline-block; margin: 4px 5px 4px 0; padding: 7px 10px;
        background: #f0f3ff; color: #4f46bc; border-radius: 999px;
        border: 1px solid #dde1ff; font-size: 0.88rem; font-weight: 600;
    }
    .clause {
        padding: 10px 12px; margin: 7px 0; border-radius: 10px;
        background: #f7fbfa; border-left: 3px solid var(--mint);
    }
    .summary-copy { font-size: 1.04rem; line-height: 1.75; color: #303a52; }

    /* High-contrast text overrides for Streamlit labels and controls */
    .stApp,
    .stApp p,
    .stApp div,
    .stApp span,
    .stApp label,
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] div,
    [data-testid="stMarkdownContainer"] li,
    [data-testid="stText"] {
        color: #17233c !important;
    }
    .hero h1,
    .hero p,
    .hero h1 span,
    .hero p span {
        color: #ffffff !important;
    }
    [data-testid="stHeader"] {
        background: transparent;
    }
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] span,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] span {
        color: #17233c !important;
    }
    [data-testid="stSidebar"] .stButton > button,
    [data-testid="stSidebar"] .stButton > button p,
    [data-testid="stSidebar"] .stButton > button span {
        color: #17233c !important;
    }
    [data-testid="stSidebar"] .stButton > button[kind="primary"],
    [data-testid="stSidebar"] .stButton > button[kind="primary"] p,
    [data-testid="stSidebar"] .stButton > button[kind="primary"] span,
    .stButton > button[kind="primary"],
    .stButton > button[kind="primary"] p,
    .stButton > button[kind="primary"] span {
        color: #ffffff !important;
    }
    [data-baseweb="tab"] *,
    [data-baseweb="tab"] {
        color: #667085 !important;
    }
    [data-baseweb="tab"][aria-selected="true"] *,
    [data-baseweb="tab"][aria-selected="true"] {
        color: #4f46bc !important;
    }
    textarea,
    input,
    [data-testid="stTextArea"] textarea,
    [data-testid="stTextInput"] input {
        color: #17233c !important;
        -webkit-text-fill-color: #17233c !important;
        caret-color: #4f46bc;
        background: #ffffff !important;
    }
    textarea::placeholder,
    input::placeholder {
        color: #7d8698 !important;
        -webkit-text-fill-color: #7d8698 !important;
    }
    [data-testid="stMetricLabel"],
    [data-testid="stMetricLabel"] p,
    [data-testid="stMetricLabel"] div {
        color: #667085 !important;
    }
    [data-testid="stMetricValue"] {
        color: #4f46bc !important;
    }
    [data-testid="stExpander"] summary,
    [data-testid="stExpander"] summary p,
    [data-testid="stExpander"] summary span,
    [data-testid="stCaptionContainer"] p,
    [data-testid="stCaptionContainer"] span {
        color: #4f5b70 !important;
    }
    [data-testid="stAlert"] p,
    [data-testid="stAlert"] span,
    [data-testid="stAlert"] div {
        color: #17233c !important;
    }
    [data-testid="stSidebar"] * {
        color: #17233c !important;
    }
    [data-testid="stSidebar"] .stButton > button[kind="primary"] *,
    [data-testid="stSidebar"] .stButton > button[kind="primary"] {
        color: #ffffff !important;
    }
    [data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] *,
    [data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] {
        color: #4f46bc !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


with st.sidebar:
    st.markdown(
        '<div class="brand"><span class="brand-mark">⚖</span><span>LegalEase</span></div>',
        unsafe_allow_html=True,
    )
    st.markdown("### Add a document")
    file = st.file_uploader(
        "Upload PDF, image, or text",
        type=["pdf", "png", "jpg", "jpeg", "txt"],
        help="PDF, scanned image, or plain text",
    )
    st.markdown('<div style="text-align:center;color:#98a0b3;font-size:.78rem;margin:.35rem 0 .7rem">OR PASTE TEXT</div>', unsafe_allow_html=True)
    pasted = st.text_area("Document text", height=150, placeholder="Paste legal or government text here...")

    analyze = st.button("Analyze document", type="primary", use_container_width=True)
    if st.button("Clear workspace", use_container_width=True, key="clear_workspace"):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()


st.markdown(
    """
    <section class="hero">
      <h1>Understand the fine print.</h1>
      <p>Turn complex legal and government documents into clear, usable information.</p>
    </section>
    """,
    unsafe_allow_html=True,
)


if analyze:
    text = extract_text(file.read(), file.name) if file else pasted.strip()
    if not text:
        st.error("Please upload a document or paste text to begin.")
    else:
        with st.spinner("Reading, simplifying, and organizing your document..."):
            summary, _ = simplify_summary(text)
            st.session_state.update(
                text=text,
                summary=summary,
                entities=extract_entities(text),
                clauses=key_clauses(text),
                qa=DocQA(text),
                history=[],
                last_question=None,
            )


if "text" in st.session_state:
    s = st.session_state
    before_score = readability(s.text)
    after_score = readability(s.summary)
    improvement = after_score - before_score

    m1, m2, m3 = st.columns(3)
    m1.metric("Document readability", f"{before_score:.1f}", "Before")
    m2.metric("Simplified readability", f"{after_score:.1f}",
              f"{improvement:+.1f} points" if improvement else "No change")
    m3.metric("Key details found",
              str(sum(len(values) for values in s.entities.values())),
              f"{len(s.clauses)} important clauses")

    t1, t2, t3, t4 = st.tabs([
        "Plain-language summary",
        "Key details",
        "Ask questions",
        "Original text",
    ])

    with t1:
        st.markdown('<div class="card card-accent"><h3>Document overview</h3>', unsafe_allow_html=True)
        st.markdown(f'<div class="summary-copy">{s.summary}</div>', unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with t2:
        left, right = st.columns([1.15, 0.85], gap="large")
        with left:
            st.markdown('<div class="card"><h3>People, places & dates</h3>', unsafe_allow_html=True)
            has_entities = False
            for label, values in s.entities.items():
                if values:
                    has_entities = True
                    st.markdown(f"<span style='color:#667085;font-size:.78rem;font-weight:700;text-transform:uppercase'>{label}</span>", unsafe_allow_html=True)
                    st.markdown(
                        "".join(f'<span class="entity">{value}</span>' for value in values),
                        unsafe_allow_html=True,
                    )
            if not has_entities:
                st.caption("No key entities were detected.")
            st.markdown("</div>", unsafe_allow_html=True)
        with right:
            st.markdown('<div class="card card-accent"><h3>Important clauses</h3>', unsafe_allow_html=True)
            if s.clauses:
                for clause in s.clauses:
                    st.markdown(f'<div class="clause">{clause}</div>', unsafe_allow_html=True)
            else:
                st.caption("No key obligation, notice, or penalty clauses were detected.")
            st.markdown("</div>", unsafe_allow_html=True)

    with t3:
        st.markdown('<div class="card"><h3>Ask about this document</h3>', unsafe_allow_html=True)
        question = st.text_input(
            "Question",
            placeholder="What are the payment deadlines?",
            label_visibility="collapsed",
        )
        ask = st.button("Get answer", type="primary")
        if ask and question.strip():
            answer, hits = s.qa.answer(question.strip())
            if s.last_question != question.strip():
                s.history.append((question.strip(), answer))
                s.last_question = question.strip()
            st.success(answer)
            with st.expander("View source passages"):
                for chunk, score in hits:
                    st.caption(f"Similarity {score:.2f}")
                    st.write(chunk)
        elif ask:
            st.warning("Enter a question first.")

        for old_question, old_answer in reversed(s.history):
            if old_question != question:
                st.markdown(
                    f"<div style='margin-top:1rem'><strong>Q:</strong> {old_question}<br>"
                    f"<strong>A:</strong> {old_answer}</div>",
                    unsafe_allow_html=True,
                )
        st.markdown("</div>", unsafe_allow_html=True)

    with t4:
        st.text_area("Extracted text", s.text, height=400)
else:
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown('<div class="card"><h3>Clear summaries</h3><p>Transform dense language into everyday wording.</p></div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="card"><h3>Important details</h3><p>Find dates, people, obligations, notices, and penalties.</p></div>', unsafe_allow_html=True)
    with c3:
        st.markdown('<div class="card"><h3>Document Q&amp;A</h3><p>Ask focused questions and see supporting passages.</p></div>', unsafe_allow_html=True)
