import streamlit as st
from io import BytesIO
from fpdf import FPDF
from main import WordSearchGenerator


def build_pdf(grid: list, placed: list, not_placed: list) -> bytes:
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.add_page()

    # Title
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, "Sopa de Letras", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # Grid
    n_cols = len(grid[0])
    n_rows = len(grid)
    page_w = pdf.w - pdf.l_margin - pdf.r_margin
    cell_size = min(page_w / n_cols, 9)

    pdf.set_font("Courier", "B", size=max(6, int(cell_size * 0.9)))
    grid_w = cell_size * n_cols
    x_start = pdf.l_margin + (page_w - grid_w) / 2

    for row in grid:
        pdf.set_x(x_start)
        for letter in row:
            pdf.cell(cell_size, cell_size, letter, border=1, align="C")
        pdf.ln(cell_size)

    pdf.ln(8)

    # Words to find
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "Palabras a encontrar:", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", size=10)

    all_words = placed + not_placed
    cols_per_row = 4
    col_w = page_w / cols_per_row
    for i, word in enumerate(all_words):
        if i % cols_per_row == 0 and i != 0:
            pdf.ln(6)
        if word in not_placed:
            pdf.set_text_color(180, 0, 0)
        else:
            pdf.set_text_color(0, 0, 0)
        pdf.cell(col_w, 6, f"- {word}")
    pdf.set_text_color(0, 0, 0)

    return bytes(pdf.output())

st.set_page_config(page_title="Generador de Sopa de Letras", layout="wide")
st.title("Generador de Sopa de Letras")

# ── Sidebar controls ──────────────────────────────────────────────────────────
with st.sidebar:
    st.header("Configuración")
    rows = st.number_input("Filas", min_value=5, max_value=30, value=15)
    cols = st.number_input("Columnas", min_value=5, max_value=30, value=15)
    words_input = st.text_area(
        "Palabras (una por línea)",
        placeholder="python\nocéano\ndatos\ngráfico",
        height=200,
    )
    generate = st.button("Generar", type="primary", use_container_width=True)

# ── Generation ────────────────────────────────────────────────────────────────
if generate:
    words = [w.strip() for w in words_input.splitlines() if w.strip()]
    if not words:
        st.warning("Por favor, ingresa al menos una palabra.")
    else:
        generator = WordSearchGenerator(int(rows), int(cols), words)
        grid, not_placed = generator.generate()
        placed = [w for w in generator.words if w not in not_placed]
        st.session_state["grid"] = grid
        st.session_state["placed"] = placed
        st.session_state["not_placed"] = not_placed

# ── Display ───────────────────────────────────────────────────────────────────
if "grid" in st.session_state:
    grid       = st.session_state["grid"]
    placed     = st.session_state["placed"]
    not_placed = st.session_state["not_placed"]

    if not_placed:
        st.warning(
            f"{len(not_placed)} palabra(s) no pudieron colocarse — prueba con una cuadrícula más grande: "
            + ", ".join(not_placed)
        )

    # Render grid as an HTML table for compact, monospaced display
    cell_style = (
        "width:2rem;height:2rem;text-align:center;font-weight:700;"
        "font-family:monospace;font-size:1rem;border:1px solid #e2e8f0;"
    )
    rows_html = "".join(
        "<tr>" + "".join(f"<td style='{cell_style}'>{c}</td>" for c in row) + "</tr>"
        for row in grid
    )
    table_html = (
        f"<table style='border-collapse:collapse;margin:0 auto'>{rows_html}</table>"
    )
    st.markdown(table_html, unsafe_allow_html=True)

    st.divider()

    # Word list
    st.subheader("Palabras a encontrar")
    badge_css = (
        "display:inline-block;padding:.2rem .65rem;border-radius:6px;"
        "font-size:.875rem;font-weight:500;margin:.2rem;"
    )
    badges = "".join(
        f"<span style='{badge_css}background:#ebf4ff;color:#2b6cb0'>{w}</span>"
        for w in placed
    ) + "".join(
        f"<span style='{badge_css}background:#fff5f5;color:#c53030;"
        f"text-decoration:line-through' title='No pudo colocarse'>{w}</span>"
        for w in not_placed
    )
    st.markdown(badges, unsafe_allow_html=True)

    st.divider()
    pdf_bytes = build_pdf(grid, placed, not_placed)
    st.download_button(
        label="Exportar PDF",
        data=pdf_bytes,
        file_name="sopa_de_letras.pdf",
        mime="application/pdf",
        use_container_width=False,
    )
