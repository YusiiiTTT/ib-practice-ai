"""
formatter_page.py

The Streamlit page for the IB paper formatter: paste questions in, get a
print-ready IB-style paper out. The logic lives in ib_formatter.py and the
HTML in ib_export.py. This file only draws the page.
"""

import copy
import re

import pandas as pd
import streamlit as st

from generator import ExamGenerationError
from ib_export import exam_to_ib_html
from ib_formatter import format_paper


EXAMPLE = """1. Which quantity is a vector?
A) Speed
B) Distance
C) Displacement
D) Time

2. A car accelerates uniformly from rest to 20 m s-1 in 8.0 s.
(a) Calculate the acceleration. [2]
(b) Calculate the distance travelled in this time. [3]
"""


def _marks_value(value):
    """A cell from the marks table -> a whole number, or None if empty."""

    if value is None or pd.isna(value):
        return None

    return int(value)


def _show_preview(page_html):
    """Show the paper inside the page, whatever Streamlit version this is.

    Newer Streamlit has st.iframe. Older versions only have
    components.html, which newer versions have deprecated.

    The exporter escapes everything that was pasted, so the pasted text
    cannot add scripts to this page.
    """

    if hasattr(st, "iframe"):
        st.iframe(page_html, height=800)
    else:
        import streamlit.components.v1 as components

        components.html(page_html, height=800, scrolling=True)


def _file_name(paper_name):
    slug = re.sub(r"[^A-Za-z0-9]+", "_", paper_name).strip("_").lower()
    return f"ib_{slug or 'paper'}.html"


def render_formatter_page():

    st.title("📄 IB paper formatter")

    st.write(
        "Paste your own questions and get a print-ready paper in IB style. "
        "The AI only finds where each question starts and ends. "
        "Your wording is copied exactly and is never rewritten."
    )

    # ---------------------------------------------
    # Paper details
    # ---------------------------------------------

    left, right = st.columns(2)

    subject = left.text_input(
        "Subject",
        value="Mathematics AA",
        key="fmt_subject"
    )

    level = right.radio(
        "Level",
        ["SL", "HL"],
        horizontal=True,
        key="fmt_level"
    )

    left, right = st.columns(2)

    paper_name = left.text_input(
        "Paper name",
        value="Paper 1",
        key="fmt_paper_name"
    )

    minutes = right.number_input(
        "Time allowed (minutes)",
        min_value=5,
        max_value=300,
        value=60,
        step=5,
        key="fmt_minutes"
    )

    # ---------------------------------------------
    # The questions
    # ---------------------------------------------

    text = st.text_area(
        "Your questions",
        height=320,
        key="fmt_text",
        placeholder=(
            "Paste your questions here, for example:\n\n" + EXAMPLE
        )
    )

    use_ai = st.checkbox(
        "Use AI to find the questions",
        value=True,
        key="fmt_use_ai",
        help=(
            "Uses 1 request from your daily limit. Without it, the "
            "questions are found from their numbers (1. 2. 3. or "
            "Question 1, Question 2 ...)."
        )
    )

    reflow = st.checkbox(
        "My text was copied from a PDF (join lines that break mid-sentence)",
        value=False,
        key="fmt_reflow"
    )

    if st.button(
        "Format paper",
        type="primary",
        use_container_width=True,
        key="fmt_go"
    ):

        try:

            with st.spinner("Formatting your paper..."):

                result = format_paper(
                    text,
                    use_ai=use_ai,
                    reflow=reflow
                )

            run_id = st.session_state.get("fmt_runs", 0) + 1

            st.session_state["fmt_runs"] = run_id
            result["run_id"] = run_id
            st.session_state["fmt_result"] = result

        except ExamGenerationError as error:

            st.session_state.pop("fmt_result", None)

            st.error(str(error))

    result = st.session_state.get("fmt_result")

    if not result:
        return

    # ---------------------------------------------
    # The result
    # ---------------------------------------------

    st.divider()

    for warning in result["warnings"]:
        st.warning(warning)

    exam = copy.deepcopy(result["exam"])
    paper = exam["papers"][0]
    questions = paper["questions"]

    how = (
        f"found by the AI ({result['model']})"
        if result["used_ai"]
        else "found from the numbering in your text"
    )

    st.success(f"{len(questions)} questions {how}.")

    st.caption(
        "Check the marks and change any that are wrong. Marks are only "
        "taken from your text, never guessed. Multiple-choice questions "
        "get 1 mark."
    )

    table = pd.DataFrame({
        "Question": list(range(1, len(questions) + 1)),
        "Marks": pd.to_numeric(
            pd.Series([q["marks"] for q in questions]),
            errors="coerce"
        ),
        "Starts with": [
            q["question"].split("\n")[0][:70] for q in questions
        ],
    })

    edited = st.data_editor(
        table,
        hide_index=True,
        disabled=["Question", "Starts with"],
        column_config={
            "Marks": st.column_config.NumberColumn(
                "Marks",
                min_value=0,
                max_value=100,
                step=1,
                format="%d"
            )
        },
        key=f"fmt_marks_{result['run_id']}"
    )

    for question, value in zip(questions, edited["Marks"]):
        question["marks"] = _marks_value(value)

    total = sum(q["marks"] or 0 for q in questions)

    if total:
        st.caption(f"Total: {total} marks")

    if result["left_out"]:

        with st.expander(
            f"Text that was not used ({len(result['left_out'])} lines)"
        ):

            st.caption(
                "Headings, instructions and anything else that is not a "
                "question. Make sure none of it belongs in a question."
            )

            st.code("\n".join(result["left_out"]), language=None)

    # Paper name and time can be changed without formatting again.
    paper["name"] = paper_name.strip() or "Paper 1"
    paper["minutes"] = int(minutes)

    config = {
        "subject": subject.strip() or "Subject",
        "level": level,
    }

    page_html = exam_to_ib_html(exam, config, include_markscheme=False)

    st.download_button(
        "Download IB-style paper (HTML)",
        data=page_html,
        file_name=_file_name(paper["name"]),
        mime="text/html",
        use_container_width=True,
        key="fmt_download"
    )

    st.caption(
        "Open the downloaded file in your browser, wait until it says the "
        "maths is rendered (it needs an internet connection), then click "
        "Print / Save as PDF."
    )

    with st.expander("Preview"):
        _show_preview(page_html)