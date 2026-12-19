"""
Streamlit interface for the multi-paper IB text formatter.

Users paste questions and markschemes together.
The formatter separates them into two independent documents.
"""

import re

import streamlit as st

from generator import ExamGenerationError
from ib_formatter import format_pasted_exam
from ib_export import (
    formatter_questions_to_ib_html,
    formatter_markscheme_to_ib_html,
)


def _show_preview(page_html, height=800):
    if hasattr(st, "iframe"):
        st.iframe(page_html, height=height)
    else:
        import streamlit.components.v1 as components
        components.html(page_html, height=height, scrolling=True)


def _filename(subject, level, suffix):
    slug = re.sub(
        r"[^A-Za-z0-9]+",
        "_",
        subject,
    ).strip("_").lower()

    return f"{slug or 'ib'}_{level.lower()}_{suffix}.html"


def _display_review(exam):
    total_questions = 0
    total_marked = 0

    st.subheader("Classification review")

    for paper in exam.get("papers", []):
        questions = paper.get("questions", [])
        markscheme = paper.get("markscheme_entries", [])

        total_questions += len(questions)
        total_marked += len(markscheme)

        with st.expander(
            f"{paper['name']} — {len(questions)} questions, "
            f"{len(markscheme)} markscheme entries",
            expanded=True,
        ):
            if paper.get("title"):
                st.caption(paper["title"])

            for index, question in enumerate(questions, start=1):
                qid = question.get("id", str(index))
                first_line = (
                    question.get("question", "")
                    .splitlines() or ["(No question text)"]
                )[0]

                marks = question.get("marks")
                marks_text = f"{marks} marks" if marks else "Marks not specified"

                st.markdown(
                    f"**Question {qid}** · {marks_text}"
                )
                st.caption(first_line[:180])

                matching = [
                    entry for entry in markscheme
                    if str(entry.get("question_id")) == str(qid)
                ]

                if matching:
                    st.caption(
                        f"Markscheme detected: {len(matching)} associated "
                        f"entry/entries."
                    )
                else:
                    st.caption(
                        "No matching markscheme entry was identified."
                    )

            if not markscheme:
                st.warning(
                    "No markscheme text was detected for this paper."
                )

    st.success(
        f"Detected {len(exam.get('papers', []))} papers, "
        f"{total_questions} questions and "
        f"{total_marked} markscheme entries."
    )


def render_formatter_page():
    st.title("📄 IB paper formatter")

    st.write(
        "Paste your questions and markscheme together. The AI will "
        "identify the papers, separate the questions from the markscheme, "
        "and organise them into two documents."
    )

    st.info(
        "The AI only classifies and organises your text. It does not "
        "solve questions or generate missing markscheme answers."
    )

    left, right = st.columns(2)

    subject = left.text_input(
        "Subject",
        value="Chemistry",
        key="fmt_subject",
    )

    level = right.radio(
        "Level",
        ["SL", "HL"],
        horizontal=True,
        key="fmt_level",
    )

    pasted_text = st.text_area(
        "Paste your questions and markscheme",
        height=420,
        key="fmt_pasted_text",
        placeholder=(
            "Paste the complete text here.\n\n"
            "You can put all questions first and the markscheme at the end, "
            "or put markscheme sections between questions or papers.\n\n"
            "Example:\n"
            "Paper 1A\n"
            "1. Question...\n"
            "2. Question...\n\n"
            "Paper 1B\n"
            "1. Question...\n\n"
            "Mark scheme: Paper 1A\n"
            "1. Answer...\n"
        ),
    )

    reflow = st.checkbox(
        "My text was copied from a PDF (join lines broken in the middle "
        "of sentences)",
        value=False,
        key="fmt_reflow",
    )

    if st.button(
        "Identify and format",
        type="primary",
        use_container_width=True,
        key="fmt_go",
    ):
        try:
            with st.spinner(
                "Identifying papers, questions and markscheme sections..."
            ):
                result = format_pasted_exam(
                    pasted_text,
                    reflow=reflow,
                )

            st.session_state["fmt_result"] = result

        except ExamGenerationError as error:
            st.session_state.pop("fmt_result", None)
            st.error(str(error))

        except Exception as error:
            st.session_state.pop("fmt_result", None)
            st.error(
                "Something went wrong while formatting the text. "
                "Please check your input and try again."
            )
            st.caption(str(error))

    result = st.session_state.get("fmt_result")

    if not result:
        return

    st.divider()

    for warning in result.get("warnings", []):
        st.warning(warning)

    if result.get("used_ai"):
        st.success(
            f"AI classification completed using {result.get('model') or 'the configured model'}."
        )
    else:
        st.warning(
            "Basic detection was used instead of AI classification. "
            "Please check the results carefully."
        )

    exam = result["exam"]

    _display_review(exam)

    if result.get("left_out"):
        with st.expander(
            f"Text not classified ({len(result['left_out'])} lines)"
        ):
            st.caption(
                "This may include headings, instructions, or text the AI "
                "could not confidently classify. Check that no question "
                "or markscheme content is missing."
            )
            st.code("\n".join(result["left_out"]), language=None)

    config = {
        "subject": subject.strip() or "Subject",
        "level": level,
    }

    question_html = formatter_questions_to_ib_html(
        exam,
        config,
    )

    markscheme_html = formatter_markscheme_to_ib_html(
        exam,
        config,
    )

    st.divider()
    st.subheader("Your exports")

    st.markdown("**1. Question paper**")
    st.write(
        "Contains all detected questions, grouped by paper. "
        "Each paper starts on a new page with a small heading."
    )

    st.download_button(
        "Download question paper (HTML)",
        data=question_html,
        file_name=_filename(subject, level, "question_paper"),
        mime="text/html",
        use_container_width=True,
        key="fmt_questions_download",
    )

    st.markdown("**2. Markscheme**")
    st.write(
        "Contains only markscheme text that you supplied, grouped by "
        "paper and question. Missing markscheme entries are not generated."
    )

    st.download_button(
        "Download markscheme (HTML)",
        data=markscheme_html,
        file_name=_filename(subject, level, "markscheme"),
        mime="text/html",
        use_container_width=True,
        key="fmt_markscheme_download",
    )

    st.caption(
        "These downloads are HTML documents designed for printing. "
        "Open each file in a browser, wait for mathematical notation to "
        "render, then choose Print → Save as PDF."
    )

    with st.expander("Preview question paper"):
        _show_preview(question_html)

    with st.expander("Preview markscheme"):
        _show_preview(markscheme_html)