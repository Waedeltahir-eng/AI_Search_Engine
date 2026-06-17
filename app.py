import streamlit as st
from ddgs import DDGS
from sumy.parsers.plaintext import PlaintextParser
from sumy.nlp.tokenizers import Tokenizer
from sumy.summarizers.lsa import LsaSummarizer

# -----------------------------

# Page settings

# -----------------------------

st.set_page_config(

    page_title="AI Search Engine",

    page_icon="🔍",

    layout="wide"

)

st.title("🔍 AI Search Engine")

st.caption("Search anything and get focused AI-powered results")

# -----------------------------

# AI Summary Function

# -----------------------------

def summarize_results(results):

    """

    Combine all result bodies and summarize them

    """

    combined_text = ""

    for r in results:

        body = r.get("body", "")

        if body:

            combined_text += body + " "

    if not combined_text:

        return "No enough information to summarize."

    try:

        parser = PlaintextParser.from_string(

            combined_text,

            Tokenizer("english")

        )

        summarizer = LsaSummarizer()

        summary = summarizer(

            parser.document,

            5

        )

        final_text = ""

        for sentence in summary:

            final_text += str(sentence) + " "

        return final_text

    except Exception as e:

        return f"Summary error: {e}"

# -----------------------------

# Search Box

# -----------------------------

query = st.text_input(

    "Search:",

    placeholder="e.g. Dubai, climate change, machine learning..."

)

# -----------------------------

# Search Button

# -----------------------------

if st.button("Search") and query:

    with st.spinner("Searching and analyzing..."):

        try:

            results = []

            with DDGS() as ddgs:

                for r in ddgs.text(query, max_results=8):

                    results.append(r)

            if results:

                st.success(

                    f"Found {len(results)} results for: {query}"

                )

                # -----------------------------

                # AI Summary Section

                # -----------------------------

                st.subheader("🧠 AI Focused Answer")

                summary = summarize_results(results)

                st.write(summary)

                # -----------------------------

                # Detailed Sources

                # -----------------------------

                st.subheader("📚 Sources")

                for r in results:

                    title = r.get("title", "No title")

                    href = r.get("href", "")

                    body = r.get("body", "")

                    with st.expander(f"📄 {title}"):

                        st.markdown(

                            f"🔗 [{href}]({href})"

                        )

                        st.write(body)

            else:

                st.warning("No results found.")

        except Exception as e:
            st.error(f"Error:{e}")