"""2K26 Multivariable Calculus: class material and practice app (Streamlit + Groq)."""
import hashlib
import os
import random
import re
from pathlib import Path

import streamlit as st
from groq import Groq, RateLimitError

st.set_page_config(page_title="2K26 Multivariable Calculus", page_icon="📐")


def read_secret(name, default=""):
    """Read a value from .streamlit/secrets.toml or from an environment variable."""
    try:
        return st.secrets[name]
    except Exception:
        return os.getenv(name, default)


# ---------- SETTINGS ----------
GROQ_API_KEY = read_secret("GROQ_API_KEY")
MODEL = read_secret("GROQ_MODEL", "openai/gpt-oss-120b")
CLASS_CODE = "2K26"
SHOW_ANSWERS = True  # set to False to hide answers from students
CACHE_DIR = Path("generated_sets")
REFUSAL = "Dear, I have nothing for you because you don't belong to this class."

# ---------- SYLLABUS: after each class, add one new block at the end ----------
SYLLABUS = [
    {
        "topic": "Single variable and multivariable calculus",
        "notes": r"""
**Single variable calculus** studies functions with one input, $y=f(x)$.
Examples: $y=x^2$, $y=2x+3$.

**Multivariable calculus** studies functions with two or more inputs, such as
$z=f(x,y)$ or $w=f(x,y,z)$.
Examples: area of a rectangle $A(l,w)=lw$, volume of a box $V(l,w,h)=lwh$.
""",
    },
    {
        "topic": "Domain and range",
        "notes": r"""
**Domain:** all inputs for which the function is defined.
**Range:** all outputs the function can produce.

1. $f(x,y)=x+y$: domain is all $(x,y)$; range is all real numbers.
2. $f(x,y)=x^2+y^2$: domain is all $(x,y)$; range is $z\ge 0$.
3. $f(x,y)=\sqrt{x-y}$: domain is $x\ge y$; range is $z\ge 0$.
""",
    },
    {
        "topic": "Level curves",
        "notes": r"""
A **level curve** of $f(x,y)$ is the set of points where $f(x,y)=k$ (a constant).

1. $f=x+y$: the level curves $x+y=k$ are parallel lines.
2. $f=x^2+y^2$: for $k>0$, $x^2+y^2=k$ is a circle of radius $\sqrt{k}$.
""",
    },
    {
        "topic": "Level surfaces",
        "notes": r"""
A **level surface** of $f(x,y,z)$ is the set of points where $f(x,y,z)=k$.

1. $f=x+y+z$: the level surfaces are parallel planes.
2. $f=x^2+y^2+z^2$: for $k>0$, they are spheres of radius $\sqrt{k}$.
""",
    },
    {
        "topic": "Limits",
        "notes": r"""
The **limit** is the value $f(x,y)$ approaches as $(x,y)$ gets close to $(a,b)$,
along **every** path.

1. $\lim_{(x,y)\to(1,2)}(x+y)=3$
2. $\lim_{(x,y)\to(2,3)}xy=6$
3. $\lim_{(x,y)\to(1,1)}\dfrac{x^2-y^2}{x-y}=\lim(x+y)=2$
""",
    },
    {
        "topic": "Continuity",
        "notes": r"""
$f(x,y)$ is **continuous** at $(a,b)$ if:
1. $f(a,b)$ is defined,
2. the limit at $(a,b)$ exists,
3. the limit equals $f(a,b)$.

Example: $f=x^2+y^2$ is continuous everywhere.
Example: $f=\dfrac{1}{x-y}$ is not continuous on the line $x=y$.
""",
    },
]


def clean(text):
    """Lower case and remove extra spaces."""
    return " ".join(text.lower().split())


def is_our_class(text):
    code = CLASS_CODE.lower()
    return clean(text) in (code, f"{code} multivariable calculus")


def build_prompt(name):
    """The name decides the numbers and style, so each student gets a different set."""
    seed = int(hashlib.sha256(clean(name).encode()).hexdigest()[:8], 16)
    rng = random.Random(seed)
    numbers = rng.sample(range(2, 16), 6)
    order = rng.sample(["linear", "quadratic", "square root", "rational", "product"], 5)
    topics = "; ".join(block["topic"] for block in SYLLABUS)
    prompt = rf"""Write practice material for a beginner multivariable calculus class.
Topics covered so far (use ONLY these): {topics}.
Keep everything simple: small integers, one or two steps, no epsilon-delta,
no derivatives, no integrals, no polar coordinates.
To make this set unique, build functions from these numbers: {numbers},
and prefer these function types in this order: {", ".join(order)}.

Formatting rules (very important):
- Write EVERY mathematical expression in LaTeX. Use $...$ inside a sentence.
- Put each main function or limit on its own line, with a blank line before
  and after, written as $$...$$.
- Never use \( \), \[ \], code blocks, backticks, tables or plain-text maths
  such as x^2 or sqrt(x).
- Leave a blank line between steps.

Solve every example step by step in very easy English, one small idea per step.
Say why each step is done and check every calculation.

Use exactly this layout:

### Example 1: <topic>
**Question:** <question>

**Step 1:** <explanation and formula>

**Step 2:** <explanation and formula>

**Step 3:** <explanation and formula>

**Final answer:** <answer>

(exactly 6 examples, covering the topics, each with 2 to 4 steps)

===PROBLEMS===
### Problem 1
<one clear instruction, for example: Find the limit.>

$$<the function or limit>$$

(exactly 10 problems, at least 4 of them on limits, no solutions)

===ANSWERS===
1. <short answer in LaTeX>
(10 answers, one per line)"""
    return prompt, seed % 1_000_000


def fix_math(text):
    """Turn every formula style the AI may use into one Streamlit can display."""
    # remove code fences and backticks, which show formulas as plain code
    text = re.sub(r"```[a-zA-Z]*", "", text).replace("`", "")
    # \[ ... \]  becomes a centred formula on its own line
    text = re.sub(r"(?<!\\)\\\[(.+?)\\\]",
                  lambda m: f"\n\n$$\n{m.group(1).strip()}\n$$\n\n", text, flags=re.S)
    # \( ... \)  becomes an inline formula
    text = re.sub(r"\\\((.+?)\\\)",
                  lambda m: f"${m.group(1).strip()}$", text, flags=re.S)
    return text


def split_sections(text):
    """Return (examples, problems, answers), or None if the reply is incomplete."""
    text = fix_math(text)
    parts = re.split(r"===\s*(?:PROBLEMS|ANSWERS)\s*===", text)
    if len(parts) != 3:
        return None
    examples, problems, answers = (p.strip() for p in parts)
    if len(re.findall(r"^### Example", examples, re.M)) < 5:
        return None
    if len(re.findall(r"^### Problem", problems, re.M)) != 10:
        return None
    return examples, problems, answers


def get_practice_set(name):
    """Load this student's saved set, or generate a new one with Groq."""
    prompt, seed = build_prompt(name)
    key = hashlib.sha256(f"{clean(name)}|{prompt}".encode()).hexdigest()
    path = CACHE_DIR / f"{key}.md"
    if path.exists():
        return split_sections(path.read_text(encoding="utf-8"))

    client = Groq(api_key=GROQ_API_KEY)
    reply = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        seed=seed,
        max_completion_tokens=6000,
        reasoning_effort="low",
    )
    text = reply.choices[0].message.content or ""
    sections = split_sections(text)
    if sections:
        CACHE_DIR.mkdir(exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return sections


# ---------- PAGE ----------
st.title("📐 Multivariable Calculus")
st.write("Class material, examples and practice problems for batch 2K26.")

with st.form("login"):
    name = st.text_input("Your name")
    class_text = st.text_input("Your class", placeholder="Year and subject")
    if st.form_submit_button("Show my material"):
        st.session_state.student = (name.strip(), class_text)

if "student" not in st.session_state:
    st.stop()

name, class_text = st.session_state.student
if not name or not class_text.strip():
    st.warning("Please enter both your name and your class.")
    st.stop()
if not is_our_class(class_text):
    st.error(REFUSAL)
    st.stop()

st.success(f"Welcome, {name}!")
material_tab, examples_tab, practice_tab = st.tabs(
    ["Class material", "Your examples", "Your practice problems"]
)

with material_tab:
    for block in SYLLABUS:
        with st.expander(block["topic"]):
            st.markdown(block["notes"])

if not GROQ_API_KEY:
    st.error("GROQ_API_KEY is missing. Please tell your teacher.")
    st.stop()

sections = None
try:
    with st.spinner("Preparing your personal set..."):
        sections = get_practice_set(name)
except RateLimitError:
    st.warning("Too many requests right now. Wait a minute, then press the button again.")
except Exception as error:
    st.error(f"Could not create your set: {error}")

if sections:
    examples, problems, answers = sections
    with examples_tab:
        st.markdown(examples)
    with practice_tab:
        st.markdown(problems)
        if SHOW_ANSWERS:
            with st.expander("Check your answers (try the problems first)"):
                st.markdown(answers)
else:
    for tab in (examples_tab, practice_tab):
        with tab:
            st.info("Your set is not ready. Press 'Show my material' again.")
