
import streamlit as st
import requests
from gtts import gTTS
from langdetect import detect, LangDetectException
from io import BytesIO
from datetime import datetime

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="LingoAI Translator",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>

/* Main application */
.stApp {
    background: linear-gradient(135deg, #eef2ff, #f8fafc);
}

/* Remove default top spacing */
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1200px;
}

/* Hero section */
.hero {
    background: linear-gradient(120deg, #312e81, #4f46e5, #7c3aed);
    padding: 35px 25px;
    border-radius: 20px;
    text-align: center;
    color: white;
    margin-bottom: 25px;
    box-shadow: 0 8px 25px rgba(49, 46, 129, 0.18);
}

.hero h1 {
    color: white;
    font-size: 42px;
    font-weight: 800;
    margin-bottom: 10px;
}

.hero p {
    color: #e0e7ff;
    font-size: 16px;
    margin: 5px 0;
}

/* Section cards */
.section-card {
    background: white;
    padding: 22px;
    border-radius: 16px;
    border: 1px solid #e2e8f0;
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.05);
    margin-bottom: 18px;
}

.section-title {
    color: #312e81;
    font-size: 22px;
    font-weight: 750;
    margin-bottom: 12px;
}

/* Feature cards */
.feature-card {
    background: white;
    padding: 20px;
    border-radius: 15px;
    text-align: center;
    border: 1px solid #e2e8f0;
    min-height: 125px;
}

.feature-card h3 {
    color: #4338ca;
    font-size: 18px;
}

.feature-card p {
    color: #64748b;
    font-size: 14px;
}

/* Footer */
.footer {
    background: #1e1b4b;
    color: white;
    padding: 24px;
    border-radius: 15px;
    text-align: center;
    margin-top: 35px;
}

.footer p {
    color: #c7d2fe;
    margin: 5px;
    font-size: 13px;
}

/* Buttons */
.stButton > button {
    border-radius: 10px;
    font-weight: 600;
    min-height: 42px;
}

/* Text areas */
textarea {
    border-radius: 10px !important;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #eef2ff;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# LANGUAGE LIST
# --------------------------------------------------

LANGUAGES = {
    "English": "en",
    "Telugu": "te",
    "Hindi": "hi",
    "Tamil": "ta",
    "Kannada": "kn",
    "Malayalam": "ml",
    "Bengali": "bn",
    "Marathi": "mr",
    "Gujarati": "gu",
    "Punjabi": "pa",
    "Urdu": "ur",
    "French": "fr",
    "German": "de",
    "Spanish": "es",
    "Italian": "it",
    "Portuguese": "pt",
    "Japanese": "ja",
    "Korean": "ko",
    "Chinese": "zh-CN",
    "Russian": "ru",
    "Arabic": "ar"
}

DETECTION_CODES = {
    "zh-cn": "zh-CN",
    "zh-tw": "zh-CN"
}


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "translation_history" not in st.session_state:
    st.session_state.translation_history = []

if "translated_text" not in st.session_state:
    st.session_state.translated_text = ""

if "detected_language" not in st.session_state:
    st.session_state.detected_language = ""

if "audio_bytes" not in st.session_state:
    st.session_state.audio_bytes = None

if "audio_language" not in st.session_state:
    st.session_state.audio_language = None


# --------------------------------------------------
# LANGUAGE DETECTION
# --------------------------------------------------

def detect_language(text):

    try:
        detected_code = detect(text.strip())
        detected_code = DETECTION_CODES.get(
            detected_code.lower(), detected_code
        )

        for language, code in LANGUAGES.items():
            if code.lower() == detected_code.lower():
                return language, code

        return None, detected_code

    except LangDetectException:
        return None, None


# --------------------------------------------------
# TRANSLATION FUNCTION
# --------------------------------------------------

def translate_text(text, source_code, target_code):

    url = "https://api.mymemory.translated.net/get"

    params = {
        "q": text,
        "langpair": f"{source_code}|{target_code}"
    }

    try:
        response = requests.get(
            url,
            params=params,
            timeout=20
        )

        response.raise_for_status()

        data = response.json()

        if data.get("responseStatus") != 200:
            message = data.get(
                "responseDetails",
                "Translation service returned an error."
            )
            raise ValueError(message)

        translated = data.get("responseData", {}).get(
            "translatedText", ""
        )

        if not translated:
            raise ValueError("No translation was returned.")

        return translated

    except requests.exceptions.Timeout:
        raise Exception(
            "The translation service took too long to respond. Try again."
        )

    except requests.exceptions.ConnectionError:
        raise Exception(
            "Unable to connect to the translation service. "
            "Check your internet connection."
        )

    except requests.exceptions.RequestException as error:
        raise Exception(f"Translation API error: {error}")


# --------------------------------------------------
# AUDIO GENERATION
# --------------------------------------------------

def generate_audio(text, language_code):

    audio_file = BytesIO()

    speech = gTTS(
        text=text,
        lang=language_code,
        slow=False
    )

    speech.write_to_fp(audio_file)
    audio_file.seek(0)

    return audio_file.getvalue()


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown("""
<div class="hero">
    <h1>🌍 LingoAI Translator</h1>
    <p>Break language barriers with intelligent multilingual translation.</p>
    <p>Translate • Listen • Download • Communicate</p>
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown("## 🌍 LingoAI")
    st.caption("Your multilingual communication assistant")

    st.divider()

    st.markdown("### ✨ Features")

    st.write("🔹 Multiple language translation")
    st.write("🔹 Automatic language detection")
    st.write("🔹 Text-to-speech audio")
    st.write("🔹 Download translations")
    st.write("🔹 Translation history")

    st.divider()

    st.markdown("### 📊 Session Statistics")

    st.metric(
        "Translations completed",
        len(st.session_state.translation_history)
    )

    st.metric(
        "Available languages",
        len(LANGUAGES)
    )

    st.divider()

    if st.button("🗑️ Clear Translation History",
                 use_container_width=True):

        st.session_state.translation_history = []
        st.success("Translation history cleared.")
        st.rerun()


# --------------------------------------------------
# FEATURE CARDS
# --------------------------------------------------

feature1, feature2, feature3 = st.columns(3)

with feature1:
    st.markdown("""
    <div class="feature-card">
        <h3>🌐 Translation</h3>
        <p>Translate text between multiple languages.</p>
    </div>
    """, unsafe_allow_html=True)

with feature2:
    st.markdown("""
    <div class="feature-card">
        <h3>🔊 Audio</h3>
        <p>Listen to translated text using speech generation.</p>
    </div>
    """, unsafe_allow_html=True)

with feature3:
    st.markdown("""
    <div class="feature-card">
        <h3>📥 Download</h3>
        <p>Save your translations and generated audio.</p>
    </div>
    """, unsafe_allow_html=True)


st.write("")


# --------------------------------------------------
# TRANSLATION SECTION
# --------------------------------------------------

st.markdown("""
<div class="section-card">
    <div class="section-title">✍️ Translation Workspace</div>
    <p>Enter your text, select the languages, and translate.</p>
</div>
""", unsafe_allow_html=True)


col1, col2 = st.columns([1, 1])

with col1:

    source_language = st.selectbox(
        "Source Language",
        ["Auto Detect"] + list(LANGUAGES.keys()),
        index=0,
        key="source_language"
    )

with col2:

    target_language = st.selectbox(
        "Target Language",
        list(LANGUAGES.keys()),
        index=1,
        key="target_language"
    )


# Language swap
swap_col1, swap_col2, swap_col3 = st.columns([1, 1, 4])

with swap_col1:

    if st.button("🔄 Swap Languages"):

        if source_language == "Auto Detect":
            st.warning(
                "Select a source language manually before swapping."
            )
        else:
            st.session_state.source_language = target_language
            st.session_state.target_language = source_language
            st.rerun()


# Input text
input_text = st.text_area(
    "Enter Text to Translate",
    height=180,
    placeholder="Type or paste your text here...",
    key="input_text"
)

character_count = len(input_text)

st.caption(f"📝 Characters: {character_count} / 450")


# --------------------------------------------------
# TRANSLATE BUTTON
# --------------------------------------------------

translate_col, clear_col = st.columns([2, 1])

with translate_col:

    translate_button = st.button(
        "🚀 Translate Now",
        type="primary",
        use_container_width=True
    )

with clear_col:

    clear_button = st.button(
        "🧹 Clear Text",
        use_container_width=True
    )


if clear_button:

    st.session_state.input_text = ""
    st.session_state.translated_text = ""
    st.session_state.audio_bytes = None
    st.session_state.detected_language = ""

    st.rerun()


# --------------------------------------------------
# TRANSLATION PROCESS
# --------------------------------------------------

if translate_button:

    if not input_text.strip():

        st.warning("Please enter some text before translating.")

    elif len(input_text) > 450:

        st.error(
            "Please limit your input to 450 characters "
            "for this translation request."
        )

    elif source_language == target_language:

        st.warning(
            "Source and target languages are the same. "
            "Please select different languages."
        )

    else:

        try:

            with st.spinner("Translating your text..."):

                if source_language == "Auto Detect":

                    detected_name, detected_code = detect_language(
                        input_text
                    )

                    if not detected_code:
                        st.error(
                            "Could not detect the language. "
                            "Please select the source language manually."
                        )
                        st.stop()

                    if detected_code == LANGUAGES[target_language]:
                        st.warning(
                            "Detected language is the same as the target language."
                        )
                        st.stop()

                    actual_source_code = detected_code

                    source_display_name = (
                        detected_name if detected_name
                        else detected_code
                    )

                    st.session_state.detected_language = (
                        source_display_name
                    )

                else:

                    actual_source_code = LANGUAGES[source_language]
                    source_display_name = source_language

                    st.session_state.detected_language = ""

                result = translate_text(
                    input_text,
                    actual_source_code,
                    LANGUAGES[target_language]
                )

                st.session_state.translated_text = result
                st.session_state.audio_bytes = None

                history_item = {
                    "source": source_display_name,
                    "target": target_language,
                    "original": input_text,
                    "translated": result,
                    "time": datetime.now().strftime("%d-%m-%Y %I:%M %p")
                }

                st.session_state.translation_history.insert(
                    0, history_item
                )

                st.session_state.translation_history = (
                    st.session_state.translation_history[:20]
                )

                st.success("Translation completed successfully!")

        except Exception as error:

            st.error(f"Translation failed: {error}")


# --------------------------------------------------
# TRANSLATION RESULT
# --------------------------------------------------

if st.session_state.translated_text:

    st.divider()

    st.markdown("""
    <div class="section-card">
        <div class="section-title">✅ Translation Result</div>
        <p>Your translated text is ready.</p>
    </div>
    """, unsafe_allow_html=True)

    if st.session_state.detected_language:

        st.info(
            f"Detected source language: "
            f"{st.session_state.detected_language}"
        )

    translated_output = st.text_area(
        "Translated Text",
        value=st.session_state.translated_text,
        height=180,
        key="translated_output"
    )

    # Download translated text
    st.download_button(
        label="📥 Download Translation (.txt)",
        data=st.session_state.translated_text,
        file_name="translated_text.txt",
        mime="text/plain",
        use_container_width=True
    )

    st.write("")


    # --------------------------------------------------
    # AUDIO GENERATOR
    # --------------------------------------------------

    st.markdown("""
    <div class="section-card">
        <div class="section-title">🔊 Audio Generator</div>
        <p>Convert your translated text into spoken audio.</p>
    </div>
    """, unsafe_allow_html=True)

    audio_col1, audio_col2 = st.columns([1, 1])

    with audio_col1:

        if st.button(
            "🎧 Generate Audio",
            type="primary",
            use_container_width=True
        ):

            try:

                with st.spinner("Generating audio..."):

                    audio_data = generate_audio(
                        st.session_state.translated_text,
                        LANGUAGES[target_language]
                    )

                    st.session_state.audio_bytes = audio_data
                    st.session_state.audio_language = target_language

                st.success("Audio generated successfully!")

            except Exception as error:

                st.error(
                    "Unable to generate audio for this language. "
                    f"Details: {error}"
                )

    with audio_col2:

        if st.session_state.audio_bytes:

            st.download_button(
                "📥 Download Audio (.mp3)",
                data=st.session_state.audio_bytes,
                file_name="translation_audio.mp3",
                mime="audio/mpeg",
                use_container_width=True
            )

    if st.session_state.audio_bytes:

        st.audio(
            st.session_state.audio_bytes,
            format="audio/mp3"
        )


# --------------------------------------------------
# TRANSLATION HISTORY
# --------------------------------------------------

st.divider()

st.markdown("""
<div class="section-card">
    <div class="section-title">🕘 Recent Translation History</div>
    <p>Review your previous translations from this session.</p>
</div>
""", unsafe_allow_html=True)


if st.session_state.translation_history:

    for index, item in enumerate(
        st.session_state.translation_history
    ):

        with st.expander(
            f"🌐 {item['source']} → {item['target']} | {item['time']}"
        ):

            st.markdown("**Original Text**")
            st.write(item["original"])

            st.markdown("**Translated Text**")
            st.write(item["translated"])

else:

    st.info(
        "No translation history available yet. "
        "Your translations will appear here."
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown("""
<hr>

<div class="footer">
    <h3>🌍 LingoAI Translator</h3>
    <p>Breaking language barriers through Artificial Intelligence.</p>
    <p>Developed for CodeAlpha Artificial Intelligence Internship</p>
    <p>Built using Python | Streamlit | MyMemory API | gTTS</p>
    <p>© 2026 LingoAI. All Rights Reserved.</p>
</div>
""", unsafe_allow_html=True)
