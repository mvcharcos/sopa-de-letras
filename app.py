import requests
import streamlit as st
from fpdf import FPDF
from main import WordSearchGenerator


# ── LLM ───────────────────────────────────────────────────────────────────────
def generate_sentences(words: list, api_key: str) -> list:
    prompt = (
        "Genera una frase corta y sencilla en español para cada una de las siguientes palabras: "
        + ", ".join(words)
        + ".\nEn cada frase reemplaza la palabra con ___.\n"
        "Devuelve únicamente las frases, una por línea, sin numeración ni explicaciones."
    )
    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json={"model": "openai/gpt-4o-mini", "messages": [{"role": "user", "content": prompt}]},
        timeout=30,
    )
    response.raise_for_status()
    content = response.json()["choices"][0]["message"]["content"]
    sentences = [line.strip() for line in content.strip().splitlines() if line.strip()]
    blank = "_" * max(len(w) for w in words)
    return [s.replace("___", blank) for s in sentences]


def generate_paragraph(words: list, api_key: str) -> str:
    blank = "_" * max(len(w) for w in words)
    prompt = (
        "Escribe un párrafo corto y sencillo en español que use todas las siguientes palabras: "
        + ", ".join(words)
        + ".\nReemplaza cada una de esas palabras con ___ en el texto.\n"
        "Devuelve únicamente el párrafo, sin explicaciones ni título."
    )
    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json={"model": "openai/gpt-4o-mini", "messages": [{"role": "user", "content": prompt}]},
        timeout=30,
    )
    response.raise_for_status()
    content = response.json()["choices"][0]["message"]["content"].strip()
    return content.replace("___", blank)


# ── PDF helpers ───────────────────────────────────────────────────────────────
MIN_CELL = 5  # mm — below this, move to a new page

MIN_CELL = 5  # mm — below this, move to a new page
GRID_MARGIN = 8  # mm safety buffer to avoid last-row overflow

def pdf_grid(pdf: FPDF, grid: list, page_w: float) -> None:
    n_cols = len(grid[0])
    n_rows = len(grid)
    available_h = pdf.h - pdf.b_margin - pdf.get_y() - GRID_MARGIN
    cell_size = min(page_w / n_cols, available_h / n_rows)

    if cell_size < MIN_CELL:
        pdf.add_page()
        available_h = pdf.h - pdf.b_margin - pdf.get_y() - GRID_MARGIN
        cell_size = min(page_w / n_cols, available_h / n_rows)

    x_start = pdf.l_margin + (page_w - cell_size * n_cols) / 2
    pdf.set_font("Courier", "B", size=max(6, int(cell_size * 0.9)))
    pdf.set_auto_page_break(False)
    for row in grid:
        pdf.set_x(x_start)
        for letter in row:
            pdf.cell(cell_size, cell_size, letter, border=1, align="C")
        pdf.ln(cell_size)
    pdf.set_auto_page_break(True, pdf.b_margin)


def pdf_title(pdf: FPDF, title: str) -> None:
    if title:
        pdf.set_font("Helvetica", "B", 20)
        pdf.cell(0, 12, title, align="C", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(2)


def build_pdf(grid, grid2, grid3, grid4, placed, sentences, paragraph, title="") -> bytes:
    pdf = FPDF(orientation="P", unit="mm", format="A4")

    H1 = 18   # heading font size
    BODY = 13  # body font size
    LH = 8    # line height for body text

    # ── Ejercicio 1 ──
    pdf.add_page()
    page_w = pdf.w - pdf.l_margin - pdf.r_margin
    pdf_title(pdf, title)
    pdf.set_font("Helvetica", "B", H1)
    pdf.cell(0, 12, "Ejercicio 1", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", size=BODY)
    pdf.multi_cell(0, LH, "Busque estas palabras en la sopa de letras")
    pdf.ln(3)
    pdf.multi_cell(0, LH, ", ".join(placed))
    pdf.ln(8)
    pdf_grid(pdf, grid, page_w)

    # ── Ejercicio 2 ──
    pdf.add_page()
    pdf_title(pdf, title)
    pdf.set_font("Helvetica", "B", H1)
    pdf.cell(0, 12, "Ejercicio 2", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", size=BODY)
    pdf.multi_cell(0, LH, "Traduzca estas palabras a su idioma nativo; luego búsquelas en la sopa de letras, en castellano.")
    pdf.ln(3)
    pdf.multi_cell(0, LH, ", ".join(placed))
    pdf.ln(6)
    for i, word in enumerate(placed, 1):
        pdf.set_font("Helvetica", size=BODY)
        label = f"{i}.  {word}  "
        pdf.cell(pdf.get_string_width(label), 12, label)
        line_x = pdf.get_x()
        line_y = pdf.get_y() + 10
        pdf.line(line_x, line_y, pdf.l_margin + page_w, line_y)
        pdf.ln(14)
    pdf.ln(4)
    pdf_grid(pdf, grid2, page_w)

    # ── Ejercicio 3 ──
    pdf.add_page()
    pdf_title(pdf, title)
    pdf.set_font("Helvetica", "B", H1)
    pdf.cell(0, 12, "Ejercicio 3", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", size=BODY)
    pdf.multi_cell(0, LH, "Coloque la palabra que corresponda en la frase correcta; luego búsquelas en la sopa de letras.")
    pdf.ln(3)
    pdf.multi_cell(0, LH, ", ".join(placed))
    pdf.ln(6)
    blank_marker = "_" * max(len(w) for w in placed)
    blank_w = max(len(w) for w in placed) * 3.5
    for i, sentence in enumerate(sentences, 1):
        parts = sentence.split(blank_marker, 1)
        pdf.set_font("Helvetica", size=BODY)
        prefix = f"{i}.  {parts[0]}"
        pdf.cell(pdf.get_string_width(prefix), 12, prefix)
        line_x = pdf.get_x()
        line_y = pdf.get_y() + 10
        line_end = line_x + blank_w
        pdf.line(line_x, line_y, line_end, line_y)
        if len(parts) > 1 and parts[1]:
            pdf.set_x(line_end)
            pdf.cell(pdf.get_string_width(parts[1]), 12, parts[1])
        pdf.ln(14)
    pdf.ln(6)
    pdf_grid(pdf, grid3, page_w)

    # ── Ejercicio 4 ──
    pdf.add_page()
    pdf_title(pdf, title)
    pdf.set_font("Helvetica", "B", H1)
    pdf.cell(0, 12, "Ejercicio 4", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", size=BODY)
    pdf.multi_cell(0, LH, "Coloque en el párrafo, en los espacios en blanco, las palabras que correspondan:")
    pdf.ln(3)
    pdf.multi_cell(0, LH, ", ".join(placed))
    pdf.ln(6)
    if paragraph:
        blank_marker = "_" * max(len(w) for w in placed)
        parts = paragraph.split(blank_marker)
        line_w = blank_w
        for idx, part in enumerate(parts):
            if part:
                pdf.set_font("Helvetica", size=BODY)
                pdf.write(LH, part)
            if idx < len(parts) - 1:
                line_x = pdf.get_x()
                line_y = pdf.get_y() + LH - 2
                pdf.line(line_x, line_y, line_x + line_w, line_y)
                pdf.set_x(line_x + line_w)
    pdf.ln(12)
    pdf.set_font("Helvetica", size=BODY)
    pdf.multi_cell(0, LH, "Ahora, busque en la Sopa de letras las palabras colocadas en el sitio correspondiente en el párrafo anterior.")
    pdf.ln(6)
    pdf_grid(pdf, grid4, page_w)

    return bytes(pdf.output())


# ── HTML grid helper ──────────────────────────────────────────────────────────
def render_grid_html(grid: list, cell_style: str) -> str:
    rows_html = "".join(
        "<tr>" + "".join(f"<td style='{cell_style}'>{c}</td>" for c in row) + "</tr>"
        for row in grid
    )
    return f"<table style='border-collapse:collapse;margin:0 auto'>{rows_html}</table>"


# ── App ───────────────────────────────────────────────────────────────────────
st.set_page_config(page_title="Generador de Sopa de Letras", layout="wide")
st.title("Generador de Sopa de Letras")

# ── Query params ──────────────────────────────────────────────────────────────
params = st.query_params
default_rows      = int(params.get("rows", 12))
default_cols      = int(params.get("cols", 12))
default_words     = "\n".join(params.get("words", "").split(",")) if "words" in params else ""
default_sentences = params.get("sentences", "").split("|") if "sentences" in params else []
default_paragraph = params.get("paragraph", "")
default_title     = params.get("title", "")

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("Configuración")
    rows = st.number_input("Filas", min_value=5, max_value=30, value=default_rows)
    cols = st.number_input("Columnas", min_value=5, max_value=30, value=default_cols)
    words_input = st.text_area(
        "Palabras (una por línea)",
        value=default_words,
        placeholder="python\nocéano\ndatos\ngráfico",
        height=200,
    )
    generate = st.button("Generar", type="primary", use_container_width=True)


# Auto-generate when params are provided via URL
if "words" in params and "grid" not in st.session_state:
    generate = True

# ── Generation ────────────────────────────────────────────────────────────────
if generate:
    words = [w.strip() for w in words_input.splitlines() if w.strip()]
    if not words:
        st.warning("Por favor, ingresa al menos una palabra.")
    else:
        generator  = WordSearchGenerator(int(rows), int(cols), words)
        grid, not_placed = generator.generate()
        placed = [w for w in generator.words if w not in not_placed]

        generator2 = WordSearchGenerator(int(rows), int(cols), words)
        grid2, _ = generator2.generate()

        generator3 = WordSearchGenerator(int(rows), int(cols), words)
        grid3, _ = generator3.generate()

        generator4 = WordSearchGenerator(int(rows), int(cols), words)
        grid4, _ = generator4.generate()

        st.session_state.update({
            "grid": grid, "grid2": grid2, "grid3": grid3, "grid4": grid4,
            "placed": placed, "not_placed": not_placed,
        })

        try:
            api_key = st.secrets["OPENROUTER_API_KEY"]
            with st.spinner("Generando contenido con IA..."):
                if default_sentences:
                    st.session_state["sentences"] = default_sentences
                else:
                    st.session_state["sentences"] = generate_sentences(placed, api_key)

                if default_paragraph:
                    st.session_state["paragraph"] = default_paragraph
                else:
                    st.session_state["paragraph"] = generate_paragraph(placed, api_key)
        except Exception as e:
            st.warning(f"No se pudo generar contenido con IA: {e}")
            st.session_state.setdefault("sentences", [])
            st.session_state.setdefault("paragraph", "")

        st.query_params["rows"]  = str(int(rows))
        st.query_params["cols"]  = str(int(cols))
        st.query_params["words"] = ",".join(words)

# ── Title input (always visible at the top of the main area) ──────────────────
if "title" not in st.session_state:
    st.session_state["title"] = default_title
title = st.text_input("Título del test (opcional)", key="title")
if title.strip():
    st.query_params["title"] = title.strip()

# ── Display ───────────────────────────────────────────────────────────────────
if "grid" in st.session_state:
    grid       = st.session_state["grid"]
    grid2      = st.session_state["grid2"]
    grid3      = st.session_state["grid3"]
    grid4      = st.session_state["grid4"]
    placed     = st.session_state["placed"]
    not_placed = st.session_state["not_placed"]

    if not_placed:
        st.warning(
            f"{len(not_placed)} palabra(s) no pudieron colocarse — prueba con una cuadrícula más grande: "
            + ", ".join(not_placed)
        )

    cell_style = (
        "width:2rem;height:2rem;text-align:center;font-weight:700;"
        "font-family:monospace;font-size:1rem;border:1px solid #e2e8f0;"
    )

    # ── Ejercicio 1 ──
    st.markdown("**Ejercicio 1**")
    st.markdown("Busque estas palabras en la sopa de letras")
    st.markdown(", ".join(placed))
    st.divider()
    st.markdown(render_grid_html(grid, cell_style), unsafe_allow_html=True)

    st.divider()

    # ── Ejercicio 2 ──
    st.markdown("**Ejercicio 2**")
    st.markdown("Traduzca estas palabras a su idioma nativo; luego búsquelas en la sopa de letras, en castellano.")
    st.markdown(", ".join(placed))
    st.markdown("")
    for i, w in enumerate(placed, 1):
        st.markdown(f"{i}. {w} &nbsp;&nbsp;&nbsp; ___________", unsafe_allow_html=True)
    st.divider()
    st.markdown(render_grid_html(grid2, cell_style), unsafe_allow_html=True)

    st.divider()

    # ── Ejercicio 3 ──
    st.markdown("**Ejercicio 3**")
    st.markdown("Coloque la palabra que corresponda en la frase correcta; luego búsquelas en la sopa de letras.")
    st.markdown(", ".join(placed))
    st.markdown("")

    sentences_raw = st.text_area(
        "Frases (editable)",
        value="\n".join(st.session_state.get("sentences", [])),
        height=220,
        key=f"sentences_editor_{st.session_state.get('sentences_gen', 0)}",
    )
    sentences = [s.strip() for s in sentences_raw.splitlines() if s.strip()]
    st.session_state["sentences"] = sentences
    if sentences:
        st.query_params["sentences"] = "|".join(sentences)

    st.divider()
    st.markdown(render_grid_html(grid3, cell_style), unsafe_allow_html=True)

    st.divider()

    # ── Ejercicio 4 ──
    st.markdown("**Ejercicio 4**")
    st.markdown("Coloque en el párrafo, en los espacios en blanco, las palabras que correspondan:")
    st.markdown(", ".join(placed))
    st.markdown("")

    paragraph_raw = st.text_area(
        "Párrafo (editable)",
        value=st.session_state.get("paragraph", ""),
        height=160,
        key=f"paragraph_editor_{st.session_state.get('paragraph_gen', 0)}",
    )
    paragraph = paragraph_raw.strip()
    st.session_state["paragraph"] = paragraph
    if paragraph:
        st.query_params["paragraph"] = paragraph

    st.divider()
    st.markdown("Ahora, busque en la Sopa de letras las palabras colocadas en el sitio correspondiente en el párrafo anterior.")
    st.markdown(render_grid_html(grid4, cell_style), unsafe_allow_html=True)

    st.divider()

    pdf_bytes = build_pdf(grid, grid2, grid3, grid4, placed, sentences, paragraph, st.session_state.get("title", ""))
    st.download_button(
        label="Exportar PDF",
        data=pdf_bytes,
        file_name="sopa_de_letras.pdf",
        mime="application/pdf",
        use_container_width=False,
    )
