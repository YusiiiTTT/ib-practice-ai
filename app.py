import base64
import datetime
import html
import re

import streamlit as st

from generator import (
    ExamGenerationError,
    exam_to_markdown,
    generate_exam,
)


# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="IB Practice AI",
    page_icon="📚",
    layout="centered",
)


# ==================================================
# 1B. WHICH TOOL?
# The formatter is the main tool. The generator below
# only runs when it is chosen in the sidebar.
# ==================================================

tool = st.sidebar.radio(
    "What do you want to do?",
    ["Format my own paper", "Generate a practice exam"],
    key="tool_choice"
)

if tool == "Format my own paper":

    from formatter_page import render_formatter_page

    render_formatter_page()

    st.stop()


# ==================================================
# 2. IB SYLLABUS DATA
# True = HL-only subtopic
# ==================================================

TOPIC_DATA = {
    "Mathematics AA": [
        ("Topic 1: Number and algebra", [
            ("1.1", "Scientific notation", False),
            ("1.2", "Arithmetic sequences and series", False),
            ("1.3", "Geometric sequences and series", False),
            ("1.4", "Financial applications", False),
            ("1.5", "Exponents and logarithms", False),
            ("1.6", "Simple deductive proof", False),
            ("1.7", "Further exponents and logarithms", False),
            ("1.8", "Sum of infinite geometric sequences", False),
            ("1.9", "The binomial theorem", False),
            ("1.10", "Counting principles and binomial theorem for rational exponents", True),
            ("1.11", "Partial fractions", True),
            ("1.12", "Complex numbers", True),
            ("1.13", "Polar and Euler forms of complex numbers", True),
            ("1.14", "Complex roots of polynomials and De Moivre's theorem", True),
            ("1.15", "Proof by mathematical induction, contradiction and counterexample", True),
            ("1.16", "Systems of linear equations", True),
        ]),
        ("Topic 2: Functions", [
            ("2.1", "Straight-line equations", False),
            ("2.2", "Function basics", False),
            ("2.3", "Graph sketching", False),
            ("2.4", "Key graph features", False),
            ("2.5", "Composite and inverse functions", False),
            ("2.6", "Quadratic functions", False),
            ("2.7", "Quadratic equations and discriminant", False),
            ("2.8", "Rational functions", False),
            ("2.9", "Exponential and logarithmic functions", False),
            ("2.10", "Solving equations", False),
            ("2.11", "Graph transformations", False),
            ("2.12", "Polynomial functions", True),
            ("2.13", "Advanced rational functions", True),
            ("2.14", "Odd and even functions", True),
            ("2.15", "Modulus graphs and equations", True),
            ("2.16", "Advanced transformations", True),
        ]),
        ("Topic 3: Geometry and trigonometry", [
            ("3.1", "3D geometry", False),
            ("3.2", "Triangle trigonometry", False),
            ("3.3", "Trig applications", False),
            ("3.4", "Circles and radians", False),
            ("3.5", "Unit circle", False),
            ("3.6", "Trig identities", False),
            ("3.7", "Circular functions", False),
            ("3.8", "Trig equations", False),
            ("3.9", "Reciprocal and inverse trig", True),
            ("3.10", "Compound angle identities", True),
            ("3.11", "Trig graph symmetries", True),
            ("3.12", "Vector basics", True),
            ("3.13", "Scalar product", True),
            ("3.14", "Vector lines", True),
            ("3.15", "Coincident and skew lines", True),
            ("3.16", "Vector product", True),
            ("3.17", "Vector planes", True),
            ("3.18", "Line-plane intersections", True),
        ]),
        ("Topic 4: Statistics and probability", [
            ("4.1", "Sampling", False),
            ("4.2", "Data presentation", False),
            ("4.3", "Central tendency and spread", False),
            ("4.4", "Linear correlation", False),
            ("4.5", "Probability basics", False),
            ("4.6", "Combined events", False),
            ("4.7", "Discrete random variables", False),
            ("4.8", "Binomial distribution", False),
            ("4.9", "Normal distribution", False),
            ("4.10", "Regression lines", False),
            ("4.11", "Conditional probability", False),
            ("4.12", "Standard normal distribution", False),
            ("4.13", "Bayes' theorem", True),
            ("4.14", "Continuous random variables", True),
        ]),
        ("Topic 5: Calculus", [
            ("5.1", "Limits and derivatives", False),
            ("5.2", "Increasing and decreasing functions", False),
            ("5.3", "Power rule differentiation", False),
            ("5.4", "Tangents and normals", False),
            ("5.5", "Integration basics", False),
            ("5.6", "Differentiation rules", False),
            ("5.7", "Second derivatives", False),
            ("5.8", "Optimization and curve sketching", False),
            ("5.9", "Kinematics", False),
            ("5.10", "Indefinite integration", False),
            ("5.11", "Definite integrals and area", False),
            ("5.12", "Continuity and differentiability", True),
            ("5.13", "L'Hôpital's rule", True),
            ("5.14", "Implicit differentiation and related rates", True),
            ("5.15", "Advanced integration", True),
            ("5.16", "Integration by substitution and parts", True),
            ("5.17", "Volumes of revolution", True),
            ("5.18", "Differential equations and Euler's method", True),
            ("5.19", "Maclaurin series", True),
        ]),
    ],
    "Physics": [
        ("A: Space, time and motion", [
            ("A.1", "Kinematics", False),
            ("A.2", "Forces and momentum", False),
            ("A.3", "Work, energy and power", False),
            ("A.4", "Rigid body mechanics", True),
            ("A.5", "Galilean and special relativity", True),
        ]),
        ("B: The particulate nature of matter", [
            ("B.1", "Thermal energy transfers", False),
            ("B.2", "Greenhouse effect", False),
            ("B.3", "Gas laws", False),
            ("B.4", "Thermodynamics", True),
            ("B.5", "Current and circuits", False),
        ]),
        ("C: Wave behaviour", [
            ("C.1", "Simple harmonic motion", False),
            ("C.2", "Wave model", False),
            ("C.3", "Wave phenomena", False),
            ("C.4", "Standing waves and resonance", False),
            ("C.5", "Doppler effect", False),
        ]),
        ("D: Fields", [
            ("D.1", "Gravitational fields", False),
            ("D.2", "Electric and magnetic fields", False),
            ("D.3", "Motion in electromagnetic fields", False),
            ("D.4", "Induction", True),
        ]),
        ("E: Nuclear and quantum physics", [
            ("E.1", "Structure of the atom", False),
            ("E.2", "Quantum physics", True),
            ("E.3", "Radioactive decay", False),
            ("E.4", "Fission", False),
            ("E.5", "Fusion and stars", False),
        ]),
    ],
    "Chemistry": [
        ("Structure 1: Models of the particulate nature of matter", [
            ("S1.1", "Introduction to the particulate nature of matter", False),
            ("S1.2", "The nuclear atom", False),
            ("S1.3", "Electron configurations", False),
            ("S1.4", "Counting particles by mass: The mole", False),
            ("S1.5", "Ideal gases", False),
        ]),
        ("Structure 2: Models of bonding and structure", [
            ("S2.1", "The ionic model", False),
            ("S2.2", "The covalent model", False),
            ("S2.3", "The metallic model", False),
            ("S2.4", "From models to materials", False),
        ]),
        ("Structure 3: Classification of matter", [
            ("S3.1", "The periodic table: Classification of elements", False),
            ("S3.2", "Functional groups: Classification of organic compounds", False),
        ]),
        ("Reactivity 1: What drives chemical reactions?", [
            ("R1.1", "Measuring enthalpy changes", False),
            ("R1.2", "Energy cycles in reactions", False),
            ("R1.3", "Energy from fuels", False),
            ("R1.4", "Entropy and spontaneity", True),
        ]),
        ("Reactivity 2: How much, how fast and how far?", [
            ("R2.1", "How much? The amount of chemical change", False),
            ("R2.2", "How fast? The rate of chemical change", False),
            ("R2.3", "How far? The extent of chemical change", False),
        ]),
        ("Reactivity 3: What are the mechanisms of chemical change?", [
            ("R3.1", "Proton transfer reactions", False),
            ("R3.2", "Electron transfer reactions", False),
            ("R3.3", "Electron sharing reactions", False),
            ("R3.4", "Electron-pair sharing reactions", False),
        ]),
    ],
}


# ==================================================
# 3. IB PAPER STRUCTURES
# ==================================================

PAPER_STRUCTURE = {
    "Mathematics AA": [
        {
            "name": "Paper 1",
            "title": "Non-calculator",
            "description": "Questions completed without a graphical display calculator (GDC).",
        },
        {
            "name": "Paper 2",
            "title": "Calculator",
            "description": "Questions where graphical display calculator use is permitted and appropriate.",
        },
    ],
    "Physics": [
        {
            "name": "Paper 1A",
            "title": "Multiple choice",
            "description": "Multiple-choice questions testing knowledge, understanding and application.",
        },
        {
            "name": "Paper 1B",
            "title": "Data-based and experimental",
            "description": (
                "Questions involving experimental methods, data processing, "
                "graphs, uncertainties and interpretation."
            ),
        },
        {
            "name": "Paper 2",
            "title": "Structured responses",
            "description": (
                "Short-answer questions, calculations, explanations and "
                "extended-response questions."
            ),
        },
    ],
    "Chemistry": [
        {
            "name": "Paper 1A",
            "title": "Multiple choice",
            "description": "Multiple-choice questions testing knowledge, understanding and application.",
        },
        {
            "name": "Paper 1B",
            "title": "Data-based and experimental",
            "description": (
                "Questions involving experimental methods, data processing, "
                "graphs, uncertainties and interpretation."
            ),
        },
        {
            "name": "Paper 2",
            "title": "Structured responses",
            "description": (
                "Short-answer questions, calculations, explanations and "
                "extended-response questions."
            ),
        },
    ],
}


# ==================================================
# 4. CHECKBOX CALLBACK FUNCTIONS
# ==================================================

def update_subtopics(parent_key, child_keys):
    selected = st.session_state[parent_key]
    for key in child_keys:
        st.session_state[key] = selected


def update_parent(parent_key, child_keys):
    st.session_state[parent_key] = all(st.session_state[key] for key in child_keys)


# ==================================================
# 4B. IB-STYLE HTML EXPORTER (now lives in ib_export.py)
# ==================================================

from ib_export import exam_to_ib_html


# ==================================================
# 5. HELPER FUNCTIONS
# ==================================================

def count_selected_topics(selected_topics):
    return sum(len(subtopics) for subtopics in selected_topics.values())


def build_exam_config(
    subject,
    level,
    selected_topics,
    difficulty,
    selected_papers,
    additional_requirements,
):
    return {
        "subject": subject,
        "level": level,
        "topics": selected_topics,
        "difficulty": difficulty,
        "paper_structure": selected_papers,
        "additional_requirements": additional_requirements,
    }


def _render_question_images_streamlit(images):
    for img in images or []:
        mime = img.get("mime_type", "image/png")
        b64 = img.get("data_b64", "")
        caption = html.escape(img.get("caption") or "Diagram")
        if not b64:
            continue
        if mime == "image/svg+xml":
            st.markdown(
                f'<div style="text-align:center;margin:8px 0;">'
                f'<img src="data:{mime};base64,{b64}" alt="{caption}" '
                f'style="max-width:100%;height:auto;border:1px solid #e5e7eb;padding:6px;background:#fff;">'
                f'<div style="font-size:0.85rem;color:#6b7280;margin-top:4px;">{caption}</div>'
                f"</div>",
                unsafe_allow_html=True,
            )
        else:
            st.image(
                base64.b64decode(b64),
                caption=img.get("caption") or "Diagram",
                use_container_width=True,
            )


def render_exam(exam, config):
    st.header("Your practice examination")

    missing = exam.get("missing_papers") or []
    if missing:
        st.warning(
            "Some requested papers were not returned in the output: "
            + ", ".join(missing)
        )

    if exam.get("verified"):
        st.caption(
            "✅ A second AI pass ran and checked the draft (best-effort only — "
            "it does not guarantee full accuracy, so double-check key calculations)."
        )
    elif exam.get("verify_requested"):
        st.warning(
            "The second check could not be completed (for example because a "
            "usage limit was reached), so the answers were not double-checked. "
            "Check the calculations yourself."
        )
    else:
        st.caption(
            "The answers were not double-checked. AI can make mistakes, "
            "so check the calculations yourself."
        )

    for paper in exam["papers"]:
        heading = paper["name"]
        if paper["title"]:
            heading += f" — {paper['title']}"

        st.subheader(heading)

        total_marks = sum(q["marks"] or 0 for q in paper["questions"])
        details = []
        if paper["minutes"]:
            details.append(f"{paper['minutes']} minutes")
        if total_marks:
            details.append(f"{total_marks} marks")
        if details:
            st.caption(" · ".join(details))

        for number, question in enumerate(paper["questions"], start=1):
            with st.container(border=True):
                marks = f" [{question['marks']} marks]" if question["marks"] else ""
                st.markdown(f"**Question {number}**{marks}")
                st.markdown(question["question"])

                _render_question_images_streamlit(question.get("images"))

                with st.expander("Show markscheme"):
                    st.markdown(question["markscheme"])

    include_ms = st.checkbox(
        "Include markscheme at the back of the downloaded paper",
        value=True,
    )

    col_dl1, col_dl2 = st.columns(2)
    with col_dl1:
        st.download_button(
            "Download IB-style paper (HTML / Print to PDF)",
            data=exam_to_ib_html(exam, config, include_markscheme=include_ms),
            file_name=f"ib_practice_{config['subject'].lower().replace(' ', '_')}.html",
            mime="text/html",
            type="primary",
            use_container_width=True,
        )
    with col_dl2:
        st.download_button(
            "Download Markdown (.md)",
            data=exam_to_markdown(exam, config, include_markscheme=include_ms),
            file_name="ib_practice_exam.md",
            mime="text/markdown",
            use_container_width=True,
        )

    st.caption(
        "Export notes: HTML/PDF requires internet access for KaTeX math rendering "
        "(wait for 'Math rendered' before printing). Markdown exports keep diagram "
        "specs as text rather than embedded images."
    )

    timing_logs = st.session_state.get("exam_timing_logs", [])
    timings = exam.get("timings", [])

    with st.expander("Generation timing", expanded=False):
        st.caption(
            f"Model: {exam.get('model')} | "
            f"Total: {exam.get('total_s', '?')}s | "
            f"Verified: {exam.get('verified')}"
        )
        if timings:
            st.dataframe(timings, use_container_width=True)
        if timing_logs:
            st.code("\n".join(timing_logs), language="text")


# ==================================================
# 6. HEADER
# ==================================================

st.title("📚 IB Practice AI")

st.write(
    "Generate original IB-style practice examinations "
    "for Mathematics AA, Physics and Chemistry."
)

st.caption(
    "Select your syllabus coverage, customize your preferences "
    "and prepare for your next assessment."
)

st.divider()


# ==================================================
# 7. SUBJECT AND LEVEL SELECTION
# ==================================================

st.header("Create a practice examination")

col1, col2 = st.columns(2)

with col1:
    subject = st.selectbox("Subject", ["Mathematics AA", "Physics", "Chemistry"])

with col2:
    level = st.selectbox("Level", ["SL", "HL"])

st.divider()


# ==================================================
# 8. TOPIC AND SUBTOPIC SELECTION
# ==================================================

st.subheader("1. Select your topics")
st.caption("Select an entire topic or expand it to choose individual subtopics.")

selected_topics = {}

for topic_index, (topic_name, subtopics) in enumerate(TOPIC_DATA[subject]):
    available_subtopics = [
        item for item in subtopics if level == "HL" or not item[2]
    ]
    parent_key = f"parent_{subject}_{level}_{topic_index}"
    child_keys = [
        f"child_{subject}_{level}_{topic_index}_{code}"
        for code, name, hl_only in available_subtopics
    ]

    if parent_key not in st.session_state:
        st.session_state[parent_key] = False
    for key in child_keys:
        if key not in st.session_state:
            st.session_state[key] = False

    with st.container(border=True):
        st.checkbox(
            topic_name,
            key=parent_key,
            on_change=update_subtopics,
            args=(parent_key, child_keys),
        )
        with st.expander(f"View subtopics ({len(available_subtopics)})"):
            for (code, name, hl_only), child_key in zip(available_subtopics, child_keys):
                st.checkbox(
                    f"{code} — {name}",
                    key=child_key,
                    on_change=update_parent,
                    args=(parent_key, child_keys),
                )

    chosen = [
        {"code": code, "name": name}
        for (code, name, hl_only), key in zip(available_subtopics, child_keys)
        if st.session_state[key]
    ]
    if chosen:
        selected_topics[topic_name] = chosen

topic_count = count_selected_topics(selected_topics)
st.caption(f"Selected subtopics: {topic_count}")

st.divider()


# ==================================================
# 9. DIFFICULTY
# ==================================================

st.subheader("2. Examination difficulty")

difficulty = st.select_slider(
    "How challenging should the examination be?",
    options=["Easy", "Medium", "Hard"],
    value="Medium",
)

st.divider()


# ==================================================
# 10. EXAMINATION PAPER STRUCTURE
# ==================================================

st.subheader("3. Examination structure")
st.caption("Choose which paper sections you want to include in your practice examination.")

selected_papers = []

for paper_index, paper in enumerate(PAPER_STRUCTURE[subject]):
    paper_key = f"paper_{subject}_{paper_index}"
    if paper_key not in st.session_state:
        st.session_state[paper_key] = True

    with st.container(border=True):
        st.checkbox(f"{paper['name']} — {paper['title']}", key=paper_key)
        st.caption(paper["description"])

    if st.session_state[paper_key]:
        selected_papers.append(paper)

st.info(
    "The AI will determine the number of questions, mark allocations, "
    "question distribution and estimated completion time based on your "
    "selected topics, papers and difficulty."
)


# ==================================================
# 11. ADDITIONAL REQUIREMENTS
# ==================================================

st.subheader("4. Additional requirements (optional)")
st.caption(
    "Leave this blank for a standard examination. "
    "The AI will consider any additional instructions when generating your questions."
)

additional_requirements = st.text_area(
    "What would you like the AI to consider?",
    placeholder=(
        "Examples:\n"
        "- Include more experimental questions in Paper 1B.\n"
        "- Make Paper 1A consist entirely of difficult MCQs.\n"
        "- Include more challenging calculations.\n"
        "- Focus on experimental uncertainties.\n"
        "- Include more extended-response questions.\n"
        "- Make the examination particularly challenging."
    ),
    height=140,
)

st.divider()


# ==================================================
# 12. REVIEW EXAMINATION
# ==================================================

st.subheader("5. Review your examination")
st.write("Check your selections before confirming your examination.")

if st.button("Review examination", type="primary", use_container_width=True):
    if not selected_topics:
        st.error("Please select at least one subtopic.")
    elif not selected_papers:
        st.error("Please select at least one examination paper.")
    else:
        st.session_state["exam_review"] = build_exam_config(
            subject,
            level,
            selected_topics,
            difficulty,
            selected_papers,
            additional_requirements,
        )
        st.session_state.pop("exam_result", None)
        st.session_state.pop("exam_timing_logs", None)
        st.session_state["exam_confirmed"] = False


# ==================================================
# 13. EXAMINATION REVIEW SCREEN
# ==================================================

if "exam_review" in st.session_state:
    config = st.session_state["exam_review"]
    st.divider()
    st.header("Examination overview")

    with st.container(border=True):
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Subject", config["subject"])
        with col2:
            st.metric("Level", config["level"])
        with col3:
            st.metric("Selected subtopics", count_selected_topics(config["topics"]))

        st.divider()
        st.write("**Difficulty**")
        st.write(config["difficulty"])
        st.write("**Selected syllabus coverage**")

        for topic, subtopics in config["topics"].items():
            with st.expander(f"{topic} ({len(subtopics)} subtopics)"):
                for subtopic in subtopics:
                    st.write(f"- {subtopic['code']} — {subtopic['name']}")

        st.divider()
        st.write("**Examination papers**")
        for paper in config["paper_structure"]:
            st.write(f"- {paper['name']}: {paper['title']}")

        if config["additional_requirements"]:
            st.divider()
            st.write("**Additional requirements**")
            st.write(config["additional_requirements"])

    st.caption(
        "The examination questions, marks and timings "
        "will be determined during AI generation."
    )

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Edit settings", use_container_width=True):
            del st.session_state["exam_review"]
            st.session_state.pop("exam_result", None)
            st.session_state.pop("exam_timing_logs", None)
            st.session_state["exam_confirmed"] = False
            st.rerun()

    with col2:
        if st.button("Confirm examination", type="primary", use_container_width=True):
            st.session_state["exam_confirmed"] = True


# ==================================================
# 14. CONFIRMATION
# ==================================================

if st.session_state.get("exam_confirmed", False):
    st.success("Your examination configuration is confirmed!")

    with st.expander("View configuration data"):
        st.json(st.session_state["exam_review"])

    verify_answers = st.checkbox(
        "Double-check the answers with a second AI pass",
        value=True,
        help=(
            "The AI re-solves every question and corrects the markscheme. "
            "This makes calculations more accurate, but it is slower and "
            "uses 2 requests from your daily limit instead of 1."
        ),
    )

    include_diagrams = st.checkbox(
        "Generate diagrams for questions that need them",
        value=True,
        help=(
            "Creates diagrams locally using SVG, Matplotlib and RDKit "
            "for questions containing === DIAGRAM: ... === markers."
        ),
    )

    if st.button("Generate examination", type="primary", use_container_width=True):
        progress_bar = st.progress(0.0, text="Starting...")
        timing_logs = []

        def show_progress(fraction, message):
            progress_bar.progress(
                min(fraction, 1.0),
                text=f"{message} (this can take a few minutes)",
            )

        try:
            st.session_state["exam_result"] = generate_exam(
                st.session_state["exam_review"],
                on_progress=show_progress,
                verify=verify_answers,
                on_log=timing_logs.append,
                generate_diagrams=include_diagrams,
            )
            st.session_state["exam_timing_logs"] = timing_logs
        except ExamGenerationError as error:
            st.session_state.pop("exam_result", None)
            st.session_state.pop("exam_timing_logs", None)
            st.error(str(error))

        progress_bar.empty()


# ==================================================
# 15. GENERATED EXAMINATION
# ==================================================

if "exam_result" in st.session_state:
    st.divider()
    render_exam(
        st.session_state["exam_result"],
        st.session_state["exam_review"],
    )