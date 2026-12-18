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
# 4B. IB-STYLE HTML / PRINT-TO-PDF EXPORTER
# ==================================================

_MCQ_CHECK = re.compile(r"(?m)^A\.\s+.+\n+B\.\s+.+\n+C\.\s+.+\n+D\.\s+.+")
_PART_LINE = re.compile(
    r"^\s*(\((?:[a-z]|i{1,3}|iv|v|vi{1,3})\)(?:\s+\((?:i{1,3}|iv|v|vi{1,3})\))?)\s+(.*)$"
)
_MARKS_END = re.compile(r"\[(\d+)\]\s*$")


def _md_inline_to_html(text):
    """Escape HTML while keeping KaTeX math delimiters and bold/italic intact."""
    escaped = html.escape(text)
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"\*(.+?)\*", r"<em>\1</em>", escaped)
    return escaped


def _render_question_body_html(q_text, is_mcq=False, marks=None, images=None):
    """Render question text as HTML, inserting diagrams and IB-style answer boxes."""
    lines = q_text.splitlines()
    out = []
    i = 0

    def answer_box(num_marks):
        n = num_marks if num_marks and num_marks > 0 else 2
        lines_count = max(3, min(12, n * 2 + 1))
        ruled = "".join('<div class="ans-line"></div>' for _ in range(lines_count))
        return f'<div class="answer-box">{ruled}</div>'

    def diagrams_html():
        if not images:
            return ""
        figs = []
        for img in images:
            mime = html.escape(img.get("mime_type", "image/png"))
            b64 = img.get("data_b64", "")
            caption = html.escape(img.get("caption", "Diagram"))
            if b64:
                figs.append(
                    f'<figure class="ib-figure">'
                    f'<img src="data:{mime};base64,{b64}" alt="{caption}">'
                    f"</figure>"
                )
        return "\n".join(figs)

    if is_mcq:
        stem_lines = []
        option_lines = []
        in_options = False
        for line in lines:
            stripped = line.strip()
            if re.match(r"^[A-D]\.\s+", stripped):
                in_options = True
            if in_options:
                if stripped:
                    option_lines.append(stripped)
            else:
                stem_lines.append(stripped)

        stem_html = "<br>".join(_md_inline_to_html(line) for line in stem_lines if line)
        out.append(f'<div class="q-stem">{stem_html}</div>')
        d_html = diagrams_html()
        if d_html:
            out.append(d_html)
        if option_lines:
            out.append('<table class="mcq-options">')
            for opt in option_lines:
                m = re.match(r"^([A-D]\.)\s*(.*)$", opt)
                if m:
                    out.append(
                        f'<tr><td class="opt-label">{m.group(1)}</td>'
                        f'<td class="opt-text">{_md_inline_to_html(m.group(2))}</td></tr>'
                    )
            out.append("</table>")
        return "\n".join(out)

    has_subpart_box = False
    diagrams_inserted = False
    while i < len(lines):
        raw = lines[i].rstrip()
        stripped = raw.strip()

        if not stripped:
            i += 1
            continue

        if stripped.startswith("|") and i + 1 < len(lines) and lines[i + 1].strip().startswith("|"):
            tbl = ['<table class="ib-table">']
            header = [c.strip() for c in stripped.strip("|").split("|")]
            tbl.append(
                "<thead><tr>"
                + "".join(f"<th>{_md_inline_to_html(c)}</th>" for c in header)
                + "</tr></thead><tbody>"
            )
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                row = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                tbl.append(
                    "<tr>"
                    + "".join(f"<td>{_md_inline_to_html(c)}</td>" for c in row)
                    + "</tr>"
                )
                i += 1
            tbl.append("</tbody></table>")
            out.append("\n".join(tbl))
            continue

        pm = _PART_LINE.match(stripped)
        if pm:
            if not diagrams_inserted:
                d_html = diagrams_html()
                if d_html:
                    out.append(d_html)
                diagrams_inserted = True

            label = pm.group(1)
            body = pm.group(2)
            mm = _MARKS_END.search(body)
            part_marks = int(mm.group(1)) if mm else None
            if mm:
                body = body[: mm.start()].strip()
            marks_badge = f'<span class="part-marks">[{part_marks}]</span>' if part_marks else ""
            out.append(
                f'<div class="subpart">'
                f'<div class="subpart-row">'
                f'<span class="subpart-label">{html.escape(label)}</span>'
                f'<span class="subpart-text">{_md_inline_to_html(body)}</span>'
                f"{marks_badge}"
                f"</div>"
            )
            if part_marks:
                out.append(answer_box(part_marks))
                has_subpart_box = True
            out.append("</div>")
            i += 1
            continue

        out.append(f'<p class="q-text">{_md_inline_to_html(stripped)}</p>')
        i += 1

    if not diagrams_inserted:
        d_html = diagrams_html()
        if d_html:
            out.append(d_html)

    if not has_subpart_box:
        out.append(answer_box(marks))

    return "\n".join(out)


def exam_to_ib_html(exam, config, include_markscheme=True):
    """Build a standalone, print-ready IB-style HTML examination with KaTeX math."""
    subject = config["subject"]
    level_full = "Higher level" if config["level"] == "HL" else "Standard level"
    today = datetime.date.today()
    today_str = f"{today.day} {today.strftime('%B %Y')}"
    exam_code = f"IB-{config['level']}-{subject[:3].upper()}-{today.year}"

    papers_html = []
    markscheme_html = []

    for paper in exam["papers"]:
        p_name = paper["name"]
        p_title = paper["title"]
        minutes = paper["minutes"] or 60
        total_marks = sum(q["marks"] or 0 for q in paper["questions"])
        is_mcq_paper = "1A" in p_name or "multiple choice" in p_title.lower()

        session_boxes = ""
        if not is_mcq_paper:
            cells = "".join("<td></td>" for _ in range(10))
            session_boxes = f"""
            <div class="session-box-wrap">
              <div class="session-label">Candidate session number</div>
              <table class="session-table"><tr>{cells}</tr></table>
            </div>"""

        mcq_instruction = (
            "<li>For each question, choose the answer you consider to be the best and indicate your choice on the answer sheet provided.</li>"
            if is_mcq_paper
            else "<li>Answers must be written within the answer boxes provided.</li>"
        )
        if subject == "Mathematics AA" and p_name == "Paper 1":
            calc_instruction = (
                "<li>A calculator is NOT permitted for this paper.</li>"
            )
        elif subject == "Mathematics AA" and p_name == "Paper 2":
            calc_instruction = (
                "<li>A graphical display calculator may be used.</li>"
            )
        else:
            calc_instruction = (
                "<li>A calculator may be used where permitted by the "
                "subject's examination rules.</li>"
            )

        papers_html.append(f"""
        <section class="ib-cover page-break">
          <div class="cover-top">
            <div></div>
            <div class="cover-brand">IB Practice AI</div>
          </div>
          {session_boxes}
          <div class="cover-meta">
            <h1 class="cover-subject">{html.escape(subject)}</h1>
            <h2 class="cover-level">{html.escape(level_full)}</h2>
            <h2 class="cover-paper">{html.escape(p_name)}</h2>
            <p class="cover-date">{today_str}</p>
            <p class="cover-duration">{minutes} minutes</p>
          </div>
          <div class="cover-instructions">
            <h3>Instructions to candidates</h3>
            <ul>
              <li>Write your session number in the boxes above.</li>
              <li>Do not open this examination paper until instructed to do so.</li>
              <li>Answer all questions.</li>
              {mcq_instruction}
              {calc_instruction}
              <li>The maximum mark for {html.escape(p_name.lower())} is [{total_marks} marks].</li>
            </ul>
          </div>
          <div class="cover-footer">
            <span>{len(paper['questions'])} questions</span>
            <span>{html.escape(exam_code)}</span>
          </div>
        </section>
        """)

        q_blocks = []
        ms_blocks = []
        for q_num, q in enumerate(paper["questions"], start=1):
            q_is_mcq = is_mcq_paper or bool(_MCQ_CHECK.search(q["question"]))
            marks_val = q["marks"] or (1 if q_is_mcq else None)
            q_body = _render_question_body_html(
                q["question"],
                is_mcq=q_is_mcq,
                marks=marks_val,
                images=q.get("images") or [],
            )
            header_marks = (
                f'<span class="q-marks">[{marks_val}]</span>'
                if (marks_val and not q_is_mcq)
                else ""
            )
            q_blocks.append(f"""
            <div class="question-block">
              <div class="q-row">
                <div class="q-num">{q_num}.</div>
                <div class="q-content">{q_body}</div>
                {header_marks}
              </div>
            </div>
            """)

            if include_markscheme:
                ms_lines = "<br>".join(
                    _md_inline_to_html(line) for line in q["markscheme"].splitlines() if line.strip()
                )
                ms_blocks.append(f"""
                <div class="ms-item">
                  <strong>Question {q_num}</strong> [{marks_val or 0} marks]
                  <div class="ms-body">{ms_lines}</div>
                </div>
                """)

        papers_html.append(f"""
        <section class="ib-paper page-break">
          <div class="paper-running-header">
            <span></span>
            <span class="paper-code">{html.escape(exam_code)}</span>
          </div>
          <p class="paper-lead">Answer all questions. {"" if is_mcq_paper else "Answers must be written within the answer boxes provided."}</p>
          {"".join(q_blocks)}
        </section>
        """)

        if include_markscheme:
            markscheme_html.append(f"""
            <section class="ib-markscheme page-break">
              <h2 class="ms-heading">Markscheme — {html.escape(p_name)}</h2>
              {"".join(ms_blocks)}
            </section>
            """)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{html.escape(subject)} {html.escape(level_full)} — IB Practice Examination</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css">
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js"
  onload="window.__katexReady = true; renderMathInElement(document.body, {{delimiters: [{{left: '$$', right: '$$', display: true}}, {{left: '$', right: '$', display: false}}]}}); document.getElementById('math-status').textContent = 'Math rendered (ready to print)';"></script>
<style>
  @page {{
    size: A4;
    margin: 18mm 18mm 20mm 18mm;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: Arial, Helvetica, sans-serif;
    font-size: 10.5pt;
    color: #000;
    background: #f3f4f6;
    margin: 0;
    padding: 16px;
    line-height: 1.4;
  }}
  .print-bar {{
    max-width: 210mm;
    margin: 0 auto 12px auto;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
  }}
  .math-status {{
    font-size: 9.5pt;
    color: #374151;
  }}
  .print-bar button {{
    background: #111827;
    color: #fff;
    border: none;
    padding: 8px 16px;
    font-size: 10pt;
    cursor: pointer;
    border-radius: 4px;
  }}
  .ib-cover, .ib-paper, .ib-markscheme {{
    max-width: 210mm;
    min-height: 277mm;
    margin: 0 auto 16px auto;
    background: #fff;
    padding: 18mm 18mm 16mm 18mm;
    box-shadow: 0 2px 8px rgba(0,0,0,0.08);
    position: relative;
  }}
  .cover-top {{
    display: flex;
    justify-content: space-between;
    margin-bottom: 12mm;
  }}
  .cover-brand {{
    font-size: 10pt;
    color: #444;
    letter-spacing: 0.04em;
  }}
  .session-box-wrap {{
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    margin-bottom: 14mm;
  }}
  .session-label {{
    font-size: 8.5pt;
    margin-bottom: 3px;
  }}
  .session-table {{
    border-collapse: collapse;
  }}
  .session-table td {{
    width: 7mm;
    height: 7mm;
    border: 1px solid #000;
  }}
  .cover-meta {{
    margin-top: 8mm;
    margin-bottom: 16mm;
  }}
  .cover-subject {{
    font-size: 20pt;
    font-weight: 700;
    margin: 0 0 2mm 0;
  }}
  .cover-level, .cover-paper {{
    font-size: 14pt;
    font-weight: 400;
    margin: 0 0 2mm 0;
  }}
  .cover-date, .cover-duration {{
    font-size: 11pt;
    margin: 6mm 0 1mm 0;
  }}
  .cover-instructions {{
    border-top: 1px solid #000;
    padding-top: 5mm;
    font-size: 10pt;
  }}
  .cover-instructions h3 {{
    font-size: 10.5pt;
    margin: 0 0 3mm 0;
  }}
  .cover-instructions ul {{
    margin: 0;
    padding-left: 5mm;
  }}
  .cover-instructions li {{
    margin-bottom: 2mm;
  }}
  .cover-footer {{
    position: absolute;
    bottom: 14mm;
    left: 18mm;
    right: 18mm;
    display: flex;
    justify-content: space-between;
    font-size: 9pt;
    border-top: 1px solid #000;
    padding-top: 2mm;
  }}
  .paper-running-header {{
    display: flex;
    justify-content: space-between;
    font-size: 9pt;
    margin-bottom: 6mm;
    border-bottom: 0.75pt solid #000;
    padding-bottom: 2mm;
  }}
  .paper-lead {{
    font-style: italic;
    font-size: 9.5pt;
    margin: 0 0 6mm 0;
  }}
  .question-block {{
    margin-bottom: 8mm;
    page-break-inside: avoid;
  }}
  .q-row {{
    display: flex;
    align-items: flex-start;
    gap: 4mm;
  }}
  .q-num {{
    font-weight: 700;
    min-width: 7mm;
  }}
  .q-content {{
    flex: 1;
  }}
  .q-marks, .part-marks {{
    font-weight: 700;
    min-width: 10mm;
    text-align: right;
    white-space: nowrap;
  }}
  .q-stem, .q-text {{
    margin: 0 0 3mm 0;
  }}
  .ib-figure {{
    margin: 3mm 0 4mm 0;
    text-align: center;
  }}
  .ib-figure img {{
    max-width: 85%;
    max-height: 75mm;
    height: auto;
    border: 0.5pt solid #ddd;
    padding: 2mm;
    background: #fff;
  }}
  .mcq-options {{
    border-collapse: collapse;
    margin: 2mm 0 2mm 2mm;
  }}
  .mcq-options td {{
    padding: 1.5mm 3mm 1.5mm 0;
    vertical-align: top;
  }}
  .opt-label {{
    font-weight: 700;
    width: 7mm;
  }}
  .subpart {{
    margin: 3mm 0 4mm 0;
  }}
  .subpart-row {{
    display: flex;
    align-items: flex-start;
    gap: 3mm;
    margin-bottom: 2mm;
  }}
  .subpart-label {{
    min-width: 11mm;
    font-weight: 400;
  }}
  .subpart-text {{
    flex: 1;
  }}
  .answer-box {{
    border: 1px solid #000;
    margin: 2mm 0 4mm 0;
    padding: 2mm 3mm;
    background: #fff;
  }}
  .ans-line {{
    border-bottom: 0.5pt dotted #888;
    height: 7.5mm;
  }}
  .ans-line:last-child {{
    border-bottom: none;
  }}
  .ib-table {{
    border-collapse: collapse;
    margin: 3mm 0;
    font-size: 9.5pt;
  }}
  .ib-table th, .ib-table td {{
    border: 1px solid #000;
    padding: 2mm 3mm;
    text-align: left;
  }}
  .ib-table th {{
    background: #f3f4f6;
  }}
  .ms-heading {{
    font-size: 13pt;
    border-bottom: 1px solid #000;
    padding-bottom: 2mm;
    margin-bottom: 5mm;
  }}
  .ms-item {{
    margin-bottom: 4mm;
    padding-bottom: 3mm;
    border-bottom: 0.5pt solid #ddd;
  }}
  .ms-body {{
    margin-top: 1.5mm;
  }}
  @media print {{
    body {{ background: #fff; padding: 0; }}
    .print-bar {{ display: none; }}
    .ib-cover, .ib-paper, .ib-markscheme {{
      box-shadow: none;
      margin: 0;
      padding: 0;
      min-height: auto;
    }}
    .page-break {{ page-break-after: always; }}
    .page-break:last-child {{ page-break-after: auto; }}
  }}
</style>
</head>
<body>
  <div class="print-bar">
    <span id="math-status" class="math-status">Rendering math...</span>
    <button onclick="if (!window.__katexReady) {{ alert('Wait for mathematical notation to finish rendering before printing.'); return; }} window.print();">Print / Save as PDF</button>
  </div>
  {"".join(papers_html)}
  {"".join(markscheme_html)}
</body>
</html>"""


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