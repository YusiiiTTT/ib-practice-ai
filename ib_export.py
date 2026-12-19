"""
ib_export.py

Turns an exam (papers, questions, marks) into a standalone, print-ready
IB-style HTML page. Open the file in a browser and press "Print / Save as
PDF".

Used by both tools in the app: the practice-exam generator and the paper
formatter.
"""

import datetime
import html
import re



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
        # A paper can say outright that it is multiple choice (the formatter
        # does). Otherwise guess from the name, as the generator always did.
        is_mcq_paper = bool(
            paper.get(
                "is_mcq",
                "1A" in p_name or "multiple choice" in p_title.lower(),
            )
        )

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