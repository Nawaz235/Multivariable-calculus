import hashlib
import random
import streamlit as st

# ============================================================
# MULTIVARIABLE CALCULUS PRACTICE APP
# Update this file as you cover new topics in class.
# Class access code is intentionally restricted to "2K26".
# ============================================================

st.set_page_config(
    page_title="2K26 Multivariable Calculus",
    page_icon="📘",
    layout="wide",
)

CLASS_CODE = "2K26"


def student_seed(name: str) -> int:
    """Create a stable, different question set for each student name."""
    digest = hashlib.sha256(name.strip().lower().encode("utf-8")).hexdigest()
    return int(digest[:12], 16)


def make_material(name: str):
    """Generate a reproducible set of simple examples and practice questions."""
    rng = random.Random(student_seed(name))

    # Keep values small so the questions remain suitable for beginners.
    examples = []

    # 1. Single-variable vs multivariable functions
    a, b = rng.randint(1, 4), rng.randint(1, 4)
    examples.append({
        "topic": "Single-variable and multivariable functions",
        "question": f"Classify the functions: (i) f(x) = x² + {a}x, (ii) g(x, y) = x² + y² + {b}.",
        "solution": (
            "(i) f(x) has only one independent variable, x. It is a single-variable function.\n\n"
            "(ii) g(x, y) has two independent variables, x and y. It is a multivariable function."
        ),
    })

    # 2. Domain and range
    p = rng.randint(1, 4)
    examples.append({
        "topic": "Domain and range",
        "question": f"Find the domain and range of f(x, y) = x² + y² + {p}.",
        "solution": (
            "The expression is defined for every real pair (x, y), so the domain is ℝ².\n\n"
            "Since x² ≥ 0 and y² ≥ 0, the smallest value occurs at x = 0, y = 0. "
            f"Thus f(0, 0) = {p}. The range is [{p}, ∞)."
        ),
    })

    # 3. Domain of a square-root function
    q = rng.randint(1, 5)
    examples.append({
        "topic": "Domain and range",
        "question": f"Find the domain of h(x, y) = √({q} − x² − y²).",
        "solution": (
            "For a real square root, the expression inside the root must be non-negative:\n"
            f"{q} − x² − y² ≥ 0, so x² + y² ≤ {q}.\n\n"
            f"The domain is the closed disk x² + y² ≤ {q}."
        ),
    })

    # 4. Level curves
    c = rng.randint(1, 5)
    examples.append({
        "topic": "Level curves",
        "question": f"Find the level curve of f(x, y) = x² + y² for c = {c}.",
        "solution": (
            "A level curve is obtained by setting f(x, y) equal to a constant c.\n"
            f"x² + y² = {c}.\n\n"
            "This is a circle centred at (0, 0) with radius √c."
        ),
    })

    # 5. Level surfaces
    d = rng.randint(1, 5)
    examples.append({
        "topic": "Level surfaces",
        "question": f"Describe the level surface of F(x, y, z) = x² + y² + z² when c = {d}.",
        "solution": (
            "Set F(x, y, z) = c:\n"
            f"x² + y² + z² = {d}.\n\n"
            "This is a sphere centred at the origin with radius √c."
        ),
    })

    # 6. Limit (direct substitution)
    k = rng.randint(1, 4)
    examples.append({
        "topic": "Limits",
        "question": f"Evaluate lim (x,y)→(0,0) [x² + y² + {k}].",
        "solution": (
            "The function is a polynomial and is continuous everywhere. "
            "Substitute x = 0 and y = 0:\n"
            f"0² + 0² + {k} = {k}.\n\n"
            f"The limit is {k}."
        ),
    })

    # 7. Continuity
    m = rng.randint(1, 5)
    examples.append({
        "topic": "Continuity",
        "question": f"Is f(x, y) = x² + y² + {m} continuous at (1, 1)?",
        "solution": (
            "Every polynomial in x and y is continuous at every point in ℝ². "
            "Therefore, f is continuous at (1, 1).\n\n"
            f"Also, f(1, 1) = 1 + 1 + {m} = {m + 2}."
        ),
    })

    # 8. A simple two-path limit illustration
    examples.append({
        "topic": "Limits: checking different paths",
        "question": "Investigate lim (x,y)→(0,0) [xy/(x² + y²)].",
        "solution": (
            "Approach along y = x:\n"
            "xy/(x² + y²) = x²/(2x²) = 1/2 (for x ≠ 0).\n\n"
            "Approach along y = 0:\n"
            "xy/(x² + y²) = 0.\n\n"
            "The two paths give different values, 1/2 and 0. "
            "Therefore, the limit does not exist."
        ),
    })

    # Practice set: 10 simple questions, with controlled variety.
    practice = [
        "State whether f(x) = 3x² − 2x + 1 is a single-variable or multivariable function.",
        "State whether g(x, y) = x + 2y is a single-variable or multivariable function.",
        "Find the domain of f(x, y) = x² + y².",
        "Find the domain of g(x, y) = √(9 − x² − y²).",
        "Find the range of f(x, y) = x² + y² + 2.",
        "Write the level curve of f(x, y) = x² + y² for c = 4.",
        "Describe the level curve x² + y² = 9 geometrically.",
        "Describe the level surface x² + y² + z² = 16 geometrically.",
        "Evaluate lim (x,y)→(0,0) [2x² + 3y² + 1].",
        "Is f(x, y) = x² + 3y² continuous at (1, 2)? Give a reason.",
    ]
    rng.shuffle(practice)

    return examples, practice


def render_solution_card(index, example):
    with st.expander(f"Example {index}: {example['topic']}", expanded=(index == 1)):
        st.markdown(f"**Question**\n\n{example['question']}")
        st.markdown("**Step-by-step solution**")
        st.markdown(example["solution"].replace("\n", "  \n"))


# ---------------------------- UI ----------------------------

st.title("📘 2K26 Multivariable Calculus")
st.caption("Class notes, worked examples, and daily practice")

st.info(
    "Enter your name and the class code. This learning space is currently "
    "available only to students of class 2K26."
)

with st.form("student_access_form"):
    student_name = st.text_input("Your name", placeholder="Enter your full name")
    class_code = st.text_input("Class / batch code", placeholder="For example: 2K26")
    submitted = st.form_submit_button("Open my learning material", type="primary")

if submitted:
    if not student_name.strip():
        st.error("Please enter your name.")
    elif class_code.strip().upper() != CLASS_CODE:
        st.warning("Dear, I have nothing for you because you don't belong to this class.")
        st.stop()
    else:
        st.session_state["student_name"] = student_name.strip()
        st.session_state["authorized"] = True

if st.session_state.get("authorized", False):
    name = st.session_state["student_name"]
    examples, practice = make_material(name)

    st.success(f"Welcome, {name}! Your 2K26 learning material is ready.")
    st.markdown("---")

    st.header("Today's covered material")

    with st.expander("1. Single-variable and multivariable calculus", expanded=True):
        st.markdown(
            "**Single-variable calculus:** The branch of calculus that studies "
            "functions depending on one independent variable, usually written as "
            r"$y=f(x)$."
        )
        st.markdown(
            "**Example:** $f(x)=x^2+3x$. The function depends only on $x$."
        )
        st.markdown(
            "**Multivariable calculus:** The branch of calculus that studies "
            "functions depending on two or more independent variables, such as "
            r"$z=f(x,y)$ or $w=f(x,y,z)$."
        )
        st.markdown(
            "**Example:** $f(x,y)=x^2+y^2$. The function depends on both $x$ and $y$."
        )

    with st.expander("2. Domain and range", expanded=True):
        st.markdown(
            "**Domain:** The set of all allowed input values for which a function "
            "is defined.\n\n"
            "**Range:** The set of all output values that the function can produce."
        )
        st.markdown(
            "**Example 1:** For $f(x,y)=x+y$, every real pair $(x,y)$ is allowed. "
            "Domain: $\\mathbb{R}^2$. Range: $\\mathbb{R}$."
        )
        st.markdown(
            "**Example 2:** For $g(x,y)=\\sqrt{4-x^2-y^2}$, the expression under "
            "the square root must be non-negative. Domain: "
            "$x^2+y^2\\leq 4$. Range: $[0,2]$."
        )

    with st.expander("3. Level curves"):
        st.markdown(
            "**Definition:** A level curve is obtained by setting a function "
            "of two variables equal to a constant, $f(x,y)=c$. It shows all "
            "points in the $xy$-plane where the function has the same value."
        )
        st.markdown(
            "**Example:** For $f(x,y)=x^2+y^2$, choosing $c=4$ gives "
            "$x^2+y^2=4$, a circle centred at the origin with radius 2."
        )

    with st.expander("4. Level surfaces"):
        st.markdown(
            "**Definition:** A level surface is obtained by setting a function "
            "of three variables equal to a constant, $F(x,y,z)=c$. It shows "
            "all points in three-dimensional space where the function has the same value."
        )
        st.markdown(
            "**Example:** For $F(x,y,z)=x^2+y^2+z^2$, choosing $c=9$ gives "
            "$x^2+y^2+z^2=9$, a sphere centred at the origin with radius 3."
        )

    with st.expander("5. Limits of functions of two variables"):
        st.markdown(
            "**Easy definition:** The limit describes the value that a function "
            "approaches as its input point $(x,y)$ moves closer to a particular "
            "point $(a,b)$."
        )
        st.latex(r"\\lim_{(x,y)\\to(a,b)} f(x,y)=L")
        st.markdown(
            "**Important idea:** For a two-variable limit to exist, the function "
            "must approach the same value along every possible path towards the point."
        )
        st.markdown(
            "**Example:** $\\lim_{(x,y)\\to(0,0)}(x^2+y^2+3)=3$, by direct substitution."
        )

    with st.expander("6. Continuity"):
        st.markdown(
            "**Easy definition:** A function is continuous at a point if its "
            "limit exists there and equals the actual value of the function."
        )
        st.latex(r"\\lim_{(x,y)\\to(a,b)}f(x,y)=f(a,b)")
        st.markdown(
            "**Example:** $f(x,y)=x^2+y^2$ is continuous at $(1,1)$ because "
            "its limit and its function value are both 2."
        )

    st.markdown("---")
    st.header("Worked examples")
    st.write(
        "The examples below are selected using your name. The same name will "
        "receive the same set on a later visit; a different name will normally "
        "receive a different set."
    )
    for i, example in enumerate(examples, start=1):
        render_solution_card(i, example)

    st.markdown("---")
    st.header("Practice problems")
    st.write("Try these 10 questions yourself. They are based on the topics covered in class.")
    for i, question in enumerate(practice, start=1):
        st.markdown(f"**{i}.** {question}")

    st.download_button(
        label="Download practice questions",
        data="\n".join(f"{i}. {q}" for i, q in enumerate(practice, start=1)),
        file_name=f"{name.replace(' ', '_')}_2K26_practice.txt",
        mime="text/plain",
    )

    st.markdown("---")
    st.subheader("For the instructor")
    st.markdown(
        "To add material after the next lecture, edit the **Today's covered material** "
        "section and add new worked examples or practice questions in `make_material()`."
    )
    st.caption("Instructor note: this first version uses a simple class code, not secure student authentication.")
