import streamlit as st
import pandas as pd
from pathlib import Path
import base64
import re

st.set_page_config(page_title="GB504 - ROTAS", layout="wide")

# ---------------- CSS ----------------
def local_css(file_name):
    with open(file_name) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

local_css(r"C:\Users\caiom\OneDrive\Documentos\Teste_phyton\Teste_py\Estudos\FRETADO\ROTAS\style.css")

# ---------------- HEADER ----------------
def render_header():
    st.markdown(
        """
        <header>
            <h1 style="color: var(--foreground);">GB504 - ROTAS</h1>
        </header>
        """,
        unsafe_allow_html=True
    )

# ---------------- SIDEBAR ----------------
def render_sidebar(regioes, turnos):
    st.sidebar.header("Filtros")
    regiao = st.sidebar.selectbox("Região", ["Todas"] + regioes)
    turno = st.sidebar.selectbox("Turno", ["Todos"] + turnos)
    busca = st.sidebar.text_input("Buscar por rota ou descrição")
    if st.sidebar.button("🔄 Limpar filtros"):
        regiao, turno, busca = "Todas", "Todos", ""
    return regiao, turno, busca

# ---------------- ROUTE CARD ----------------
def render_route_card(route, key):
    is_selected = (
        "selected_route" in st.session_state
        and st.session_state["selected_route"]["ROTA"] == route["ROTA"]
    )

    card_style = (
        "background-color: var(--accent); border:2px solid var(--primary);"
        if is_selected
        else "background-color: var(--card); border:1px solid var(--border);"
    )

    rota = route["ROTA"]
    descricao = route["DESCRIÇÃO ROTA"]
    regiao = route["REGIÃO"]
    turno = route["TURNO"]

    card_html = f"""
    <div onclick="document.getElementById('{key}').click()" style="{card_style} border-radius: var(--radius); padding: 1rem; margin-bottom: 0.5rem; cursor: pointer;">
        <div style="font-weight: bold; font-size: 1.1rem;">🚌 Rota {rota}</div>
        <div style="margin-top: 4px;">{descricao}</div>
        <div style="margin-top: 8px; color: var(--muted-foreground); font-size: 0.9rem;">
            📍 {regiao} &nbsp;&nbsp; 🕒 {turno}
        </div>
    </div>
    <form>
        <input type="submit" id="{key}" name="{key}" style="display:none;">
    </form>
    """

    st.markdown(card_html, unsafe_allow_html=True)
    if st.session_state.get(key):
        st.session_state["selected_route"] = route

# ---------------- ROUTE DETAILS ----------------
def render_route_card(route, key):
    is_selected = (
        "selected_route" in st.session_state
        and st.session_state["selected_route"]["ROTA"] == route["ROTA"]
    )

    # Título e infos
    rota = route["ROTA"]
    descricao = route["DESCRIÇÃO ROTA"]
    regiao = route["REGIÃO"]
    turno = route["TURNO"]

    # Texto do botão (card)
    label = f"🚌 Rota {rota}\n\n\n{descricao}\n\n\n📍 {regiao}   🕒 {turno}"

    # Botão ocupa a largura e parece um card
    clicked = st.button(label, key=key, use_container_width=True)
    if clicked:
        st.session_state["selected_route"] = route

    # CSS para estilizar como card e destacar selecionado
    card_style = (
        "background-color: var(--accent); border:2px solid var(--primary);"
        if is_selected
        else "background-color: var(--card); border:1px solid var(--border);"
    )
    st.markdown(
        f"""
        <style>
        div[data-testid="stButton"][key="{key}"] > button {{
            {card_style}
            border-radius: var(--radius);
            padding: 14px;
            text-align: left;
            white-space: pre-wrap; /* permite quebra de linha no label */
            font-weight: 500;
            color: var(--card-foreground);
        }}
        div[data-testid="stButton"][key="{key}"] > button:hover {{
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        }}
        </style>
        """,
        unsafe_allow_html=True
    )
    # ---------------- ROUTE DETAILS ----------------
def render_route_details(route):
    st.subheader(f"Detalhes da rota: {route['ROTA']}")
    st.write(route['DESCRIÇÃO ROTA'])
    st.write(f"Região: {route['REGIÃO']} | Turno: {route['TURNO']}")

    link = str(route["LINK"])
    if re.match(r"^https?://", link):
        st.markdown(f"[📄 Abrir PDF online]({link})", unsafe_allow_html=True)
    else:
        pdf_path = Path(link)
        if pdf_path.exists():
            with open(pdf_path, "rb") as f:
                pdf_bytes = f.read()
            st.download_button("⬇️ Baixar PDF", pdf_bytes, pdf_path.name, mime="application/pdf")
            b64_pdf = base64.b64encode(pdf_bytes).decode("utf-8")
            st.markdown(
                f'<iframe src="data:application/pdf;base64,{b64_pdf}" width="100%" height="600"></iframe>',
                unsafe_allow_html=True
            )
        else:
            st.error(f"Arquivo não encontrado: {pdf_path}")

# ---------------- FOOTER ----------------
def render_footer(total, exibindo):
    st.markdown(
        f"""
        <footer style="background-color: var(--card); border-top:1px solid var(--border); padding:1rem; text-align:center; color:var(--muted-foreground);">
            <span>Total de rotas: {total}</span> | <span>Exibindo: {exibindo}</span>
        </footer>
        """,
        unsafe_allow_html=True
    )

# ---------------- MAIN APP ----------------
def main():
    render_header()

    # Carregar dados
    BASE_DIR = Path(r"C:\Users\caiom\OneDrive\Documentos\Teste_phyton\Teste_py\Estudos\FRETADO\ROTAS")
    EXCEL_FILE = BASE_DIR / "LISTA_LINK.xlsx"
    df = pd.read_excel(EXCEL_FILE)
    df.columns = df.columns.str.strip().str.upper()

    regioes = sorted(df["REGIÃO"].dropna().unique())
    turnos = sorted(df["TURNO"].dropna().unique())

    regiao, turno, busca = render_sidebar(regioes, turnos)

    # Aplicar filtros
    filtered = df.copy()
    if regiao != "Todas":
        filtered = filtered[filtered["REGIÃO"] == regiao]
    if turno != "Todos":
        filtered = filtered[filtered["TURNO"] == turno]
    if busca:
        busca_lower = busca.lower()
        filtered = filtered[
            filtered["ROTA"].astype(str).str.lower().str.contains(busca_lower) |
            filtered["DESCRIÇÃO ROTA"].astype(str).str.lower().str.contains(busca_lower)
        ]

    # Layout principal
    col1, col2 = st.columns([2, 3])
    with col1:
        st.subheader("Rotas disponíveis")
        if filtered.empty:
            st.warning("Nenhuma rota encontrada")
        else:
            # Container com scroll
            st.markdown(
                """
                <div style="max-height:500px; overflow-y:auto; padding-right:8px;">
                """,
                unsafe_allow_html=True
            )

            for i, row in filtered.iterrows():
                render_route_card(row, key=f"route_{i}")

            st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        if "selected_route" in st.session_state:
            render_route_details(st.session_state["selected_route"])
        else:
            st.info("Selecione uma rota para ver os detalhes.")

    render_footer(len(df), len(filtered))

if __name__ == "__main__":
    main()

# ---------------- FOOTER ----------------
def render_footer(total, exibindo):
    st.markdown(
        f"""
        <footer style="background-color: var(--card); border-top:1px solid var(--border); padding:1rem; text-align:center; color:var(--muted-foreground);">
            <span>Total de rotas: {total}</span> | <span>Exibindo: {exibindo}</span>
        </footer>
        """,
        unsafe_allow_html=True
    )

# ---------------- MAIN APP ----------------
def main():
    render_header()

    # Carregar dados
    BASE_DIR = Path(r"C:\Users\caiom\OneDrive\Documentos\Teste_phyton\Teste_py\Estudos\FRETADO\ROTAS")
    EXCEL_FILE = BASE_DIR / "LISTA_LINK.xlsx"
    df = pd.read_excel(EXCEL_FILE)
    df.columns = df.columns.str.strip().str.upper()

    regioes = sorted(df["REGIÃO"].dropna().unique())
    turnos = sorted(df["TURNO"].dropna().unique())

    regiao, turno, busca = render_sidebar(regioes, turnos)

    # Aplicar filtros
    filtered = df.copy()
    if regiao != "Todas":
        filtered = filtered[filtered["REGIÃO"] == regiao]
    if turno != "Todos":
        filtered = filtered[filtered["TURNO"] == turno]
    if busca:
        busca_lower = busca.lower()
        filtered = filtered[
            filtered["ROTA"].astype(str).str.lower().str.contains(busca_lower) |
            filtered["DESCRIÇÃO ROTA"].astype(str).str.lower().str.contains(busca_lower)
        ]

    # Layout principal
    col1, col2 = st.columns([2, 3])
    with col1:
        st.subheader("Rotas disponíveis")
        if filtered.empty:
            st.warning("Nenhuma rota encontrada")
        else:
            # Container com scroll
            st.markdown(
                """
                <div style="max-height:500px; overflow-y:auto; padding-right:8px;">
                """,
                unsafe_allow_html=True
            )

            for i, row in filtered.iterrows():
                render_route_card(row, key=f"route_{i}")

            st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        if "selected_route" in st.session_state:
            render_route_details(st.session_state["selected_route"])
        else:
            st.info("Selecione uma rota para ver os detalhes.")

    render_footer(len(df), len(filtered))

if __name__ == "__main__":
    main()