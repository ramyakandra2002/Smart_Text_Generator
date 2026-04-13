import streamlit as st
import os
import base64
import html as htmlmod
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

st.set_page_config(page_title="Smart Text Generator", layout="wide", page_icon="✨")

# Base64-encode copy icon for inline use in HTML
with open("icons/copy.png", "rb") as f:
    copy_b64 = base64.b64encode(f.read()).decode()
copy_img = f'<img src="data:image/png;base64,{copy_b64}" width="16" height="16" style="vertical-align:middle;">'

st.markdown("""
<style>
/* ── Generate Button ── */
div.stButton > button {
    background-color: black;
    color: white;
    border: 2px solid white;
    padding: 0.5em 2em;
    border-radius: 8px;
    font-size: 16px;
    transition: all 0.2s ease;
}
div.stButton > button:hover {
    background-color: white;
    color: black;
    border: 2px solid black;
}

/* ── Output Card ── */
.output-card {
    position: relative;
    border: 1px solid #444;
    border-radius: 10px;
    padding: 16px;
    background: #0f0f1a;
    max-height: 65vh;
    overflow-y: auto;
    overflow-x: hidden;
    scrollbar-width: thin;
    scrollbar-color: #444 transparent;
}
.output-card::-webkit-scrollbar { width: 6px; }
.output-card::-webkit-scrollbar-track { background: transparent; }
.output-card::-webkit-scrollbar-thumb { background: #444; border-radius: 4px; }

/* ── Card Header Row ── */
.card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 10px;
    position: sticky;
    top: 0;
    background: #0f0f1a;
    padding-bottom: 6px;
    z-index: 1;
}
.card-header h4 { margin: 0; color: #e0e0e0; font-size: 15px; }

/* ── Copy Button ── */
.copy-btn {
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(255,255,255,0.3);
    padding: 5px 8px;
    border-radius: 6px;
    cursor: pointer;
    display: flex;
    align-items: center;
    transition: all 0.2s;
}
.copy-btn:hover { background: white; }
.copy-btn:hover img { filter: invert(1); }

/* ── Token Box ── */
.token-box {
    max-width: 780px;
    margin: 14px auto 6px auto;
    background: #1a1a2e;
    border: 1px solid #333;
    border-radius: 8px;
    padding: 10px 18px;
    font-size: 14px;
    color: #aaa;
}
.token-box span { color: #7eb8f7; font-weight: bold; }
</style>
<script>
function copyText(btn) {
    var text = btn.getAttribute('data-copy');
    navigator.clipboard.writeText(text).then(function() {
        btn.style.opacity = '0.35';
        setTimeout(function() { btn.style.opacity = '1'; }, 1200);
    });
}
</script>
""", unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════
# INPUT SECTION  (centred, max-width 780 px)
# ════════════════════════════════════════════════════════════
_, mid, _ = st.columns([1, 2, 1])

with mid:
    st.title("Smart Text Generator")
    st.write("Control the temperature and compare outputs")

    TEMPLATES = {
        "None (custom)": "",
        "YouTube Script": (
            "Write an engaging YouTube script about the following topic. "
            "Include a hook, main content, and a call to action.\nTopic: "
        ),
        "Story Writer": (
            "Write a short, compelling story based on the following idea. "
            "Make it vivid and interesting.\nIdea: "
        ),
        "Code Helper": (
            "You are an expert programmer. Explain the following concept clearly "
            "with a short code example.\nConcept: "
        ),
    }

    template_choice = st.selectbox("Prompt Template", list(TEMPLATES.keys()))
    default_text = TEMPLATES[template_choice]
    prompt = st.text_area("Enter your prompt", value=default_text, height=130)

    c1, c2 = st.columns(2)
    with c1:
        temperature = st.slider(
            "Temperature (creativity)", min_value=0.0, max_value=1.5, value=0.7, step=0.1
        )
    with c2:
        num_outputs = st.selectbox("Number of outputs to compare", [1, 2, 3], index=1)

    generate = st.button("Generate", use_container_width=True)

# ════════════════════════════════════════════════════════════
# OUTPUT SECTION  (full width)
# ════════════════════════════════════════════════════════════
if generate and prompt.strip():

    responses = []
    total_prompt_tokens = 0
    total_completion_tokens = 0

    with st.spinner("Generating..."):
        for _ in range(num_outputs):
            completion = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
            )
            responses.append(completion.choices[0].message.content)
            usage = completion.usage
            total_prompt_tokens += usage.prompt_tokens
            total_completion_tokens += usage.completion_tokens

    total_tokens = total_prompt_tokens + total_completion_tokens
    st.markdown(
        f"""<div class="token-box">
        🔢 Token Usage &nbsp;—&nbsp;
        Prompt: <span>{total_prompt_tokens}</span> &nbsp;|&nbsp;
        Completion: <span>{total_completion_tokens}</span> &nbsp;|&nbsp;
        Total: <span>{total_tokens}</span>
        </div>""",
        unsafe_allow_html=True,
    )

    st.subheader("Outputs")

    # Build all output cards as one HTML block rendered in a proper iframe
    gap = 16
    card_width = f"calc({100 // len(responses)}% - {gap}px)"

    cards_html = ""
    for i, text in enumerate(responses, 1):
        escaped_attr = htmlmod.escape(text, quote=True)
        escaped_body = htmlmod.escape(text)
        cards_html += f"""
        <div class="output-card">
            <div class="card-header">
                <h4>Output {i}</h4>
                <button class="copy-btn" data-copy="{escaped_attr}" onclick="copyText(this)">
                    <img src="data:image/png;base64,{copy_b64}" width="18" height="18">
                </button>
            </div>
            <div class="output-text">{escaped_body}</div>
        </div>"""

    full_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <style>
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{ background: transparent; font-family: sans-serif; padding: 4px; }}
        .cards-row {{
            display: flex;
            gap: {gap}px;
            align-items: flex-start;
        }}
        .output-card {{
            flex: 1;
            border: 1px solid #444;
            border-radius: 10px;
            padding: 16px;
            background: #0f0f1a;
            max-height: 65vh;
            overflow-y: auto;
            overflow-x: hidden;
            scrollbar-width: thin;
            scrollbar-color: #555 transparent;
        }}
        .output-card::-webkit-scrollbar {{ width: 6px; }}
        .output-card::-webkit-scrollbar-thumb {{ background: #555; border-radius: 4px; }}
        .card-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 12px;
            position: sticky;
            top: 0;
            background: #0f0f1a;
            padding-bottom: 8px;
            border-bottom: 1px solid #2a2a3a;
        }}
        h4 {{ color: #e0e0e0; font-size: 15px; }}
        .output-text {{
            color: #ddd;
            font-size: 16px;
            line-height: 1.75;
            white-space: pre-wrap;
            word-break: break-word;
        }}
        .copy-btn {{
            background: rgba(255,255,255,0.08);
            border: 1px solid rgba(255,255,255,0.3);
            padding: 5px 8px;
            border-radius: 6px;
            cursor: pointer;
            display: flex;
            align-items: center;
            transition: all 0.2s;
            flex-shrink: 0;
        }}
        .copy-btn:hover {{ background: white; }}
        .copy-btn:hover img {{ filter: invert(1); }}
    </style>
    </head>
    <body>
    <div class="cards-row">
        {cards_html}
    </div>
    <script>
    function copyText(btn) {{
        var text = btn.getAttribute('data-copy');
        navigator.clipboard.writeText(text).then(function() {{
            btn.style.opacity = '0.35';
            setTimeout(function() {{ btn.style.opacity = '1'; }}, 1200);
        }});
    }}
    // Auto-resize iframe height to content
    function notifyHeight() {{
        var h = document.body.scrollHeight;
        window.parent.postMessage({{type:'streamlit:setFrameHeight', height: h}}, '*');
    }}
    window.addEventListener('load', notifyHeight);
    new ResizeObserver(notifyHeight).observe(document.body);
    </script>
    </body>
    </html>"""

    import streamlit.components.v1 as components
    components.html(full_html, height=700, scrolling=False)