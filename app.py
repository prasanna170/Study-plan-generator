import streamlit as st
from cache import clear_cache
from config import DEFAULT_MODEL_NAME
from course_search import fetch_course_map
from curriculum_fetcher import fetch_curriculum_texts
from curriculum_parser import aggregate_common_topics, extract_modules_llm
from models import ParsedCurriculum
from parser import extract_profile_llm, normalize_profile
from pdf_export import create_pdf_with_links
from planner import generate_study_plan, split_into_weeks
from topic_normalizer import normalize_modules_to_topics
from university_search import find_curriculum_sources

def main():
    st.set_page_config(page_title="Dynamic Study Plan Generator", layout="wide")
    st.title("Dynamic Study Plan Generator")
    st.caption("DuckDuckGo + official curriculum fallback + ranked courses + clickable PDF")

    default_prompt = (
        "Please suggest what courses I should take to qualify for a bachelor's degree "
        "in Data Science from Lancaster University, and suggest free online courses."
    )

    user_text = st.text_area("Enter request", value=default_prompt, height=140)
    model_name = st.text_input("Ollama model name", value=DEFAULT_MODEL_NAME)
    max_course_results = st.slider("Course links per topic", 1, 5, 3)

    col1, col2 = st.columns(2)
    with col1:
        run_button = st.button("Generate dynamic plan")
    with col2:
        if st.button("Clear cache"):
            clear_cache()
            st.success("Cache cleared.")

    if run_button:
        with st.spinner("Extracting profile..."):
            raw_profile = extract_profile_llm(user_text, model_name)
            profile = normalize_profile(raw_profile)

        with st.spinner("Searching curriculum sources..."):
            sources = find_curriculum_sources(profile)

        with st.spinner("Fetching curriculum pages/PDFs..."):
            curriculum_items = fetch_curriculum_texts(sources)

        with st.spinner("Parsing official curriculum..."):
            raw_modules = extract_modules_llm(curriculum_items, profile.field, model_name=model_name)
            normalized_topics = normalize_modules_to_topics(raw_modules)
            ranked_topics = aggregate_common_topics(normalized_topics, min_frequency=1)
            parsed = ParsedCurriculum(
                source_urls=[x["url"] for x in curriculum_items],
                raw_modules=raw_modules,
                normalized_topics=ranked_topics,
                notes=[],
            )

        with st.spinner("Searching course providers..."):
            course_map = fetch_course_map(parsed.normalized_topics, max_results=max_course_results)

        with st.spinner("Generating final plan..."):
            weekly_map = split_into_weeks(parsed.normalized_topics, profile.duration_weeks)
            final_plan = generate_study_plan(profile, parsed, weekly_map, course_map, model_name)

        st.subheader("Extracted profile")
        st.json(profile.__dict__)

        st.subheader("Ranked curriculum sources")
        for i, src in enumerate(sources, start=1):
            st.markdown(f"{i}. [{src.title}]({src.url})")

        st.subheader("Raw modules extracted")
        st.write(parsed.raw_modules)

        st.subheader("Ranked normalized topics")
        for i, topic in enumerate(parsed.normalized_topics, start=1):
            st.write(f"{i}. {topic}")

        st.subheader("Ranked course suggestions")
        for topic, courses in course_map.items():
            st.markdown(f"### {topic}")
            if not courses:
                st.write("No links found.")
                continue
            for c in courses:
                st.markdown(f"{c['rank']}. **{c['title']}** — {c['provider']}  \n   {c['url']}")

        st.subheader("Final study plan")
        st.markdown(final_plan)

        pdf_data = create_pdf_with_links(final_plan, course_map)
        st.download_button(
            label="Download PDF with clickable ranked links",
            data=pdf_data,
            file_name="dynamic_study_plan.pdf",
            mime="application/pdf",
        )

if __name__ == "__main__":
    main()
