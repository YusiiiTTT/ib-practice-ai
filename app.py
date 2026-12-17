
import streamlit as st

# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="IB Practice AI",
    page_icon="📚",
    layout="centered"
)


# ==================================================
# 2. IB SYLLABUS DATA
# True = HL-only subtopic
# ==================================================

TOPIC_DATA = {

    # --------------------------------------------------
    # MATHEMATICS AA
    # --------------------------------------------------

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

    # --------------------------------------------------
    # PHYSICS
    # --------------------------------------------------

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

    # --------------------------------------------------
    # CHEMISTRY
    # --------------------------------------------------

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
# 3. QUESTION TYPES
# ==================================================

SCIENCE_QUESTION_TYPES = [
    "Multiple-choice questions",
    "Short-answer questions",
    "Data analysis and interpretation",
    "Structured questions",
    "Extended-response questions",
    "Calculation questions"
]

MATH_QUESTION_TYPES = [
    "Short-answer problems",
    "Extended-response problems",
    "Mathematical reasoning and proofs",
    "Application problems",
    "Multi-step calculations"
]


# ==================================================
# 4. CHECKBOX CALLBACK FUNCTIONS
# ==================================================

def update_subtopics(parent_key, child_keys):
    """Select or deselect every subtopic."""

    selected = st.session_state[parent_key]

    for key in child_keys:
        st.session_state[key] = selected


def update_parent(parent_key, child_keys):
    """Update the parent checkbox based on its children."""

    st.session_state[parent_key] = all(
        st.session_state[key] for key in child_keys
    )


# ==================================================
# 5. HEADER
# ==================================================

st.title("📚 IB Practice AI")

st.write(
    "An AI-powered platform that generates original "
    "IB-style practice examinations for Mathematics AA, "
    "Physics, and Chemistry, and evaluates your answers."
)

st.divider()


# ==================================================
# 6. SUBJECT AND LEVEL SELECTION
# ==================================================

st.header("Create a Practice Examination")

col1, col2 = st.columns(2)

with col1:

    subject = st.selectbox(
        "1. Select your subject",
        ["Mathematics AA", "Physics", "Chemistry"]
    )

with col2:

    level = st.selectbox(
        "2. Select your level",
        ["SL", "HL"]
    )


# ==================================================
# 7. TOPIC AND SUBTOPIC SELECTION
# ==================================================

st.subheader("3. Select your topics")

st.caption(
    "Select an entire topic to include all its subtopics, "
    "or expand it to choose individual subtopics."
)

selected_topics = {}

for topic_index, (topic_name, subtopics) in enumerate(
    TOPIC_DATA[subject]
):

    # Filter out HL-only subtopics for SL students

    available_subtopics = [
        item for item in subtopics
        if level == "HL" or not item[2]
    ]

    # Unique keys for every checkbox

    parent_key = f"parent_{subject}_{level}_{topic_index}"

    child_keys = [
        f"child_{subject}_{level}_{topic_index}_{code}"
        for code, name, hl_only in available_subtopics
    ]

    # Initialize checkbox states

    if parent_key not in st.session_state:
        st.session_state[parent_key] = False

    for key in child_keys:

        if key not in st.session_state:
            st.session_state[key] = False

    # Main topic checkbox

    st.checkbox(
        topic_name,
        key=parent_key,
        on_change=update_subtopics,
        args=(parent_key, child_keys)
    )

    # Expandable subtopic list

    with st.expander(
        f"View subtopics ({len(available_subtopics)})"
    ):

        for (code, name, hl_only), child_key in zip(
            available_subtopics, child_keys
        ):

            st.checkbox(
                f"{code} — {name}",
                key=child_key,
                on_change=update_parent,
                args=(parent_key, child_keys)
            )

    # Collect selected subtopics

    chosen = []

    for (code, name, hl_only), key in zip(
        available_subtopics, child_keys
    ):

        if st.session_state[key]:

            chosen.append({
                "code": code,
                "name": name
            })

    if chosen:
        selected_topics[topic_name] = chosen


st.divider()


# ==================================================
# 8. DIFFICULTY
# ==================================================

st.subheader("4. Select difficulty")

difficulty = st.select_slider(
    "How challenging should the examination be?",
    options=["Easy", "Medium", "Hard"],
    value="Medium"
)


st.divider()


# ==================================================
# 9. EXAMINATION FORMAT
# ==================================================

st.subheader("5. Examination format")

exam_mode = st.radio(
    "Choose your examination mode",
    ["Standard IB-style", "Custom examination"],
    horizontal=True
)


# Default settings

question_types = []

calculator_mode = "Automatically determined"

question_count = None


# --------------------------------------------------
# STANDARD IB-STYLE
# --------------------------------------------------

if exam_mode == "Standard IB-style":

    st.info(
        "The AI will determine the appropriate number of "
        "questions, question types, mark allocation, and "
        "estimated completion time based on your selected "
        "subject, level, and topics."
    )

    if subject == "Mathematics AA":

        st.write(
            "**Mathematics AA:** No multiple-choice questions. "
            "The examination will contain a mixture of "
            "short-answer and extended-response problems, "
            "with calculator requirements determined by "
            "the selected topics."
        )

    else:

        st.write(
            "**Sciences:** The examination will contain "
            "a balanced mixture of multiple-choice, "
            "data-analysis, structured, calculation, "
            "and extended-response questions, as appropriate."
        )


# --------------------------------------------------
# CUSTOM EXAMINATION
# --------------------------------------------------

else:

    st.info(
        "Customize the examination to focus on specific "
        "question types and requirements."
    )

    question_count = st.number_input(
        "Number of questions",
        min_value=1,
        max_value=50,
        value=10,
        step=1
    )

    st.write("**Question types**")

    if subject == "Mathematics AA":

        question_types = st.multiselect(
            "Select the question types you want",
            MATH_QUESTION_TYPES,
            default=[
                "Short-answer problems",
                "Extended-response problems"
            ]
        )

        calculator_mode = st.radio(
            "Calculator requirements",
            [
                "Automatically determined",
                "Calculator questions only",
                "Non-calculator questions only",
                "A mixture of both"
            ]
        )

    else:

        question_types = st.multiselect(
            "Select the question types you want",
            SCIENCE_QUESTION_TYPES,
            default=[
                "Multiple-choice questions",
                "Data analysis and interpretation",
                "Structured questions",
                "Calculation questions"
            ]
        )


st.divider()


# ==================================================
# 10. ADDITIONAL REQUIREMENTS
# ==================================================

st.subheader("6. Additional requirements (optional)")

additional_requirements = st.text_area(
    "Do you have any other preferences?",

    placeholder=(
        "Examples:\n"
        "- Focus more on difficult questions.\n"
        "- Include questions involving experiments.\n"
        "- Avoid questions involving a particular subtopic.\n"
        "- Include more mathematical derivations."
    ),

    height=120
)


st.divider()


# ==================================================
# 11. GENERATE EXAMINATION
# ==================================================

st.subheader("Ready to begin?")

st.write(
    "Review your selections and generate your "
    "personalized practice examination."
)


if st.button(
    "Generate Practice Examination",
    type="primary",
    use_container_width=True
):

    if not selected_topics:

        st.error("Please select at least one topic.")

    elif exam_mode == "Custom examination" and not question_types:

        st.error("Please select at least one question type.")

    else:

        # Store examination configuration

        exam_config = {

            "subject": subject,

            "level": level,

            "topics": selected_topics,

            "difficulty": difficulty,

            "exam_mode": exam_mode,

            "question_count": question_count,

            "question_types": question_types,

            "calculator_mode": calculator_mode,

            "additional_requirements": additional_requirements
        }

        st.success(
            "Your examination configuration is ready!"
        )

        st.write("### Examination configuration")

        st.json(exam_config)

        st.info(
            "The frontend is working! AI question generation "
            "will be connected in a later development stage."
        )
