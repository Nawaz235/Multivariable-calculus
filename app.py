import html
import os
import random
import re

import streamlit as st
import sympy as sp
from groq import Groq

MODEL = "openai/gpt-oss-120b"
REFUSAL = "My dear Candidate this subject does not belong to you in this semester"
x, y = sp.symbols("x y")

st.set_page_config(page_title="Multivariable Calculus 2K26", page_icon="📐", layout="centered")

# ---------- Look and feel ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@700&family=Source+Sans+3:wght@400;600&display=swap');
.stApp {background:#F3F6FB; color:#17213A; font-family:'Source Sans 3',sans-serif;}
h1,h2,h3 {font-family:'Bricolage Grotesque',sans-serif; color:#1F2A63;}
.hero {border-radius:18px; padding:34px 28px; margin-bottom:18px;
  background:repeating-radial-gradient(ellipse at 88% 30%, transparent 0 22px, rgba(255,255,255,.16) 23px 25px), #1F2A63;}
.hero h1 {color:#fff; margin:0; font-size:2.1rem;}
.hero p {color:#DCE3FF; margin:8px 0 0;}
.greet {background:#FFF1C7; border-left:8px solid #E8A600; border-radius:10px; padding:16px 20px; font-size:1.15rem;}
.stButton button, .stFormSubmitButton button {background:#0F766E; color:#fff; border:0; border-radius:10px; font-weight:600;}
.stButton button:hover, .stFormSubmitButton button:hover {background:#115E59; color:#fff;}
[data-testid="stExpander"] {background:#fff; border-radius:12px;}
.katex-display {overflow-x:auto; overflow-y:hidden; padding:6px 0;}
</style>
<div class="hero"><h1>Multivariable Calculus</h1>
<p>Simple definitions, solved examples and practice for batch 2K26</p></div>
""", unsafe_allow_html=True)

# ---------- Definitions in easy language ----------
TOPICS = {
"Single variable calculus": (
 "Calculus of a function that depends on **one** input, $y=f(x)$.",
 "You change one thing and watch one result. The *derivative* tells how fast the result changes; the *integral* adds up small pieces.",
 "Distance travelled depends on time: $s=f(t)$. Its rate of change is speed."),
"Multivariable calculus": (
 "Calculus of a function that depends on **two or more** inputs, such as $z=f(x,y)$.",
 "Real quantities usually depend on several things at once. We study how the result changes when those inputs change.",
 "The area of a rectangle $A=lw$ depends on both length and width."),
"Domain and range": (
 "**Domain** is the set of allowed inputs. **Range** is the set of outputs you actually get.",
 "Avoid dividing by zero, square roots of negative numbers and logarithms of zero or negative numbers.",
 r"For $f(x,y)=\sqrt{9-x^2-y^2}$ the domain is $x^2+y^2\le 9$ and the range is $0\le z\le 3$."),
"Level curves": (
 "A level curve is the set of points $(x,y)$ where $f(x,y)=k$, a constant.",
 "Cut the surface by a flat horizontal plane at height $k$, then look from above. Contour lines on a map work this way.",
 "For $f=x^2+y^2$, the curve $f=4$ is a circle of radius 2."),
"Level surfaces": (
 "A level surface is the set of points $(x,y,z)$ where $f(x,y,z)=k$.",
 "With three inputs we cannot draw the graph, so we draw the surfaces on which the value stays the same.",
 "For $f=x^2+y^2+z^2$, the surface $f=9$ is a sphere of radius 3."),
"Limits": (
 "The limit is the value $f(x,y)$ approaches as $(x,y)$ gets close to $(a,b)$.",
 "In two dimensions you can approach a point along many paths. All paths must give the same value. If two paths differ, the limit does not exist.",
 r"$\lim_{(x,y)\to(1,2)}(x+3y)=7$."),
"Continuity": (
 "$f$ is continuous at $(a,b)$ if $f(a,b)$ exists, the limit exists, and both are equal.",
 "In simple words, the surface has no hole, jump or break at that point.",
 "Every polynomial, such as $x^2+xy+y^2$, is continuous everywhere."),
"Partial differentiation": (
 "A partial derivative is the rate of change of $f$ with respect to **one** variable while the others are held **constant**.",
 r"To find $\partial f/\partial x$ (also written $f_x$), treat $y$ as a number. To find $f_y$, treat $x$ as a number. All the usual rules (power, product, quotient, chain) still apply. Geometrically, $f_x$ is the slope of the surface in the $x$ direction.",
 r"For $f=x^2y$: $f_x=2xy$ and $f_y=x^2$."),
"Higher order partial differentiation": (
 "Differentiating a partial derivative again gives a higher order partial derivative.",
 r"$f_{xx}$ means differentiate twice in $x$, $f_{yy}$ twice in $y$. $f_{xy}$ means first $x$, then $y$; $f_{yx}$ means first $y$, then $x$. When these mixed derivatives are continuous, $f_{xy}=f_{yx}$ (Clairaut's theorem).",
 r"For $f=x^2y^3$: $f_{xx}=2y^3$, $f_{yy}=6x^2y$, $f_{xy}=f_{yx}=6xy^2$."),
}


# ---------- Questions built from the roll number, answers computed exactly ----------
def make_questions(seed):
    r = random.Random(seed)
    a, b = r.sample(range(2, 8), 2)
    n, m = r.randint(2, 4), r.randint(2, 4)
    bank = [
        (a*x**n*y**m + b*x, "power rule"), (x**n + a*x*y + y**m, "sum and power rules"),
        (sp.sin(a*x + b*y), "chain rule"), (sp.cos(a*x*y), "chain rule"),
        (sp.exp(a*x + b*y), "chain rule"), (sp.exp(x*y) + a*x**n, "chain and power rules"),
        (sp.log(x**2 + a*y**2), "chain rule"), (x*sp.sin(b*y), "constant multiple and chain rules"),
        (y**m*sp.cos(a*x), "constant multiple and chain rules"), (x*sp.exp(a*y), "constant multiple and chain rules"),
        (x*y*sp.exp(x), "product rule"), (sp.sqrt(a*x**2 + b*y**2), "chain rule"),
        (x/(y + a), "quotient rule"), ((a*x + b*y)**n, "chain rule"),
        (x**n*sp.sin(y) + y**m*sp.cos(x), "sum rule"), (x*sp.log(a*y), "constant multiple rule"),
        (sp.atan(y/x), "chain rule"), ((x + a*y)/(x - b*y), "quotient rule"),
        (sp.sin(a*x)*sp.cos(b*y), "chain rule"), (a*x**n - b*x*y**m + a*b, "power rule"),
    ]
    r.shuffle(bank)
    return bank[:10], bank[10:]


def latex(e):
    return sp.latex(e, ln_notation=True, inv_trig_style="full")


def tex(e):
    return latex(sp.simplify(e))


def solve_first(f, rule):
    for v, other in ((x, y), (y, x)):
        st.markdown(f"**Differentiate with respect to ${v}$**, keeping ${other}$ constant (use the {rule}).")
        st.latex(rf"\frac{{\partial f}}{{\partial {v}}} = \frac{{\partial}}{{\partial {v}}}\left[{latex(f)}\right]")
        st.latex(rf"\boxed{{f_{v} = {tex(sp.diff(f, v))}}}")


def solve_second(f, rule):
    fx, fy = sp.diff(f, x), sp.diff(f, y)
    st.markdown(f"**Step 1: first derivatives** (use the {rule}).")
    st.latex(rf"\frac{{\partial f}}{{\partial x}} = {tex(fx)}")
    st.latex(rf"\frac{{\partial f}}{{\partial y}} = {tex(fy)}")
    st.markdown("**Step 2: differentiate again.**")
    for top, d in (("x^2", sp.diff(fx, x)), ("y^2", sp.diff(fy, y)),
                   (r"y\,\partial x", sp.diff(fx, y)), (r"x\,\partial y", sp.diff(fy, x))):
        st.latex(rf"\frac{{\partial^2 f}}{{\partial {top}}} = {tex(d)}")
    st.success("Check: the two mixed derivatives are equal.")


# ---------- Groq (earlier topics) ----------
def get_key():
    try:
        return st.secrets["GROQ_API_KEY"]
    except Exception:
        return os.getenv("GROQ_API_KEY")


def ask_groq(topic, roll):
    prompt = (
        f"Topic: {topic} (undergraduate calculus). Stay strictly inside this topic and do not add other topics. "
        "Write 5 simple solved examples, then a line containing only ===PRACTICE===, then 10 simple practice "
        f"problems without answers. Make the functions and numbers unique to student {roll}.\n"
        "Format: start each example with '### Example n'. Put each step in its own short paragraph. "
        "Write ALL mathematics in LaTeX, using $...$ inside a sentence and $$...$$ on a separate line for "
        "calculations. Never use \\( \\) or \\[ \\], code blocks, tables or plain-text maths such as x^2.")
    res = Groq(api_key=get_key()).chat.completions.create(
        model=MODEL, messages=[{"role": "user", "content": prompt}],
        reasoning_effort="low", max_completion_tokens=6000)
    return fix_math(res.choices[0].message.content)


def fix_math(text):
    """Change LaTeX brackets into the dollar signs that Streamlit can display."""
    text = re.sub(r"\\\[(.*?)\\\]", lambda m: f"\n\n$$\n{m.group(1).strip()}\n$$\n\n", text, flags=re.S)
    return re.sub(r"\\\((.*?)\\\)", lambda m: f"${m.group(1).strip()}$", text, flags=re.S)


# ---------- Login ----------
with st.form("login"):
    name = st.text_input("Your name (optional)")
    roll_in = st.text_input("Roll number", placeholder="2K26-ITUK-1 or 2K26-SEUK-1")
    if st.form_submit_button("Enter class"):
        st.session_state.entry = (name.strip(), roll_in.strip().upper())

if "entry" not in st.session_state:
    st.stop()

name, roll = st.session_state.entry
if not re.fullmatch(r"2K26-(ITUK|SEUK)-[0-9]+", roll):
    st.error(REFUSAL)
    st.stop()

who = html.escape(name or roll)
st.markdown(f'<div class="greet">👋 Welcome, <b>{who}</b> ({roll}). '
            'I am glad to see you. Let us learn one step at a time.</div>', unsafe_allow_html=True)

# ---------- Lesson ----------
topic = st.selectbox("Choose a topic", list(TOPICS))
definition, explanation, example = TOPICS[topic]
learn, solved, practice = st.tabs(["Definition", "Solved examples", "Practice"])

with learn:
    st.subheader(topic)
    st.info(definition)
    st.markdown(f"**What it means**\n\n{explanation}")
    st.markdown(f"**Example**\n\n{example}")

if topic in ("Partial differentiation", "Higher order partial differentiation"):
    first = topic == "Partial differentiation"
    worked, tasks = make_questions(f"{roll}-{topic}")
    solver = solve_first if first else solve_second
    with solved:
        for i, (f, rule) in enumerate(worked, 1):
            with st.expander(f"Example {i}", expanded=i == 1):
                st.latex(rf"f(x,y) = {latex(f)}")
                solver(f, rule)
    with practice:
        st.write("Find $f_x$ and $f_y$." if first else "Find $f_{xx}$, $f_{yy}$, $f_{xy}$ and $f_{yx}$.")
        for i, (f, rule) in enumerate(tasks, 1):
            st.markdown(f"**Question {i}**")
            st.latex(rf"f(x,y) = {latex(f)}")
            with st.expander("Check your answer"):
                solver(f, rule)
else:
    with solved:
        key = f"{roll}|{topic}"
        if st.button("Create my examples and practice problems"):
            if not get_key():
                st.error("Groq API key is missing. Add GROQ_API_KEY to .streamlit/secrets.toml.")
            else:
                try:
                    with st.spinner("Preparing your questions..."):
                        st.session_state[key] = ask_groq(topic, roll)
                except Exception as err:
                    st.error(f"Could not reach Groq. Please try again. Details: {err}")
        if key in st.session_state:
            st.markdown(st.session_state[key].partition("===PRACTICE===")[0])
            st.caption("These are AI generated. Confirm doubtful steps with your teacher.")
    with practice:
        if key in st.session_state:
            st.markdown(st.session_state[key].partition("===PRACTICE===")[2])
        else:
            st.write("First press the button in the Solved examples tab.")
