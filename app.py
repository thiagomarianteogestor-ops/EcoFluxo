
import streamlit as st
import plotly.express as px
import pandas as pd
import folium
from streamlit_folium import st_folium
import sqlite3
from datetime import datetime
from zoneinfo import ZoneInfo
import unicodedata

# BANCO DE DADOS ECOFLUXO

def criar_tabela():
    conexao = sqlite3.connect("ecofluxo.db")
    cursor = conexao.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ocorrencias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            local TEXT NOT NULL,
            tipo TEXT NOT NULL,
            descricao TEXT NOT NULL,
            data_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("PRAGMA table_info(ocorrencias)")
    colunas = [coluna[1] for coluna in cursor.fetchall()]

    if "quantidade_kg" not in colunas:
        cursor.execute("""
            ALTER TABLE ocorrencias
            ADD COLUMN quantidade_kg REAL
        """)

    if "prioridade" not in colunas:
        cursor.execute("""
            ALTER TABLE ocorrencias
            ADD COLUMN prioridade TEXT DEFAULT 'Não classificada'
        """)

    if "pontuacao" not in colunas:
        cursor.execute("""
            ALTER TABLE ocorrencias
            ADD COLUMN pontuacao INTEGER DEFAULT 0
        """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS coletores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            telefone TEXT NOT NULL,
            regiao TEXT NOT NULL,
            residuos TEXT NOT NULL,
            data_cadastro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conexao.commit()
    conexao.close()

def classificar_prioridade(tipo, quantidade_kg, descricao):

    pontos = 0
    tipo = tipo.lower()
    descricao = descricao.lower()

    # Análise do tipo de resíduo
    if tipo in ["óleo"]:
        pontos += 5
    elif tipo in ["plástico", "metal", "vidro"]:
        pontos += 2
    else:
        pontos += 1

    # Análise da quantidade
    if quantidade_kg >= 100:
        pontos += 5
    elif quantidade_kg >= 30:
        pontos += 3
    else:
        pontos += 1

    # Análise de palavras relacionadas a riscos
    palavras_risco = [
        "contaminação",
        "animais afetados",
        "morte de animais",
        "vazamento",
        "mancha de óleo",
        "água contaminada"
    ]

    for palavra in palavras_risco:
        if palavra in descricao:
            pontos += 5
            break

    # Classificação final
    if pontos >= 10:
        prioridade = "Alta"
    elif pontos >= 6:
        prioridade = "Média"
    else:
        prioridade = "Baixa"

    return prioridade, pontos



def salvar_ocorrencia(local, tipo, descricao, quantidade_kg):

    prioridade, pontos = classificar_prioridade(
        tipo,
        quantidade_kg,
        descricao
    )

    conexao = sqlite3.connect("ecofluxo.db")
    cursor = conexao.cursor()

    data_hora = datetime.now(
        ZoneInfo("America/Sao_Paulo")
    ).strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute("""
        INSERT INTO ocorrencias
        (local, tipo, descricao, data_registro,
         quantidade_kg, prioridade, pontuacao)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        local,
        tipo,
        descricao,
        data_hora,
        quantidade_kg,
        prioridade,
        pontos
    ))

    conexao.commit()
    conexao.close()


def listar_ocorrencias():
    conexao = sqlite3.connect("ecofluxo.db")

    dados = pd.read_sql_query(
        "SELECT * FROM ocorrencias ORDER BY id DESC",
        conexao
    )

    conexao.close()

    return dados

st.set_page_config(
    page_title="EcoFluxo",
    page_icon="🌱",
    layout="wide"
)

criar_tabela()

# IDENTIDADE VISUAL
st.markdown("""
<style>
.stApp {
    background-color: #F2F7F8;
}
[data-testid="stSidebar"] {
    background-color: #073B59;
}
[data-testid="stSidebar"] * {
    color: white;
}
h1, h2, h3 {
    color: #073B59;
}
.metric-card {
    background: white;
    padding: 22px;
    border-radius: 14px;
    border-left: 5px solid #159C78;
    box-shadow: 0 3px 12px rgba(0,0,0,0.05);
}
</style>
""", unsafe_allow_html=True)

# MENU LATERAL
st.sidebar.title("🌱 EcoFluxo")
st.sidebar.caption("Gestão inteligente de resíduos")
st.sidebar.divider()

pagina = st.sidebar.radio(
    "NAVEGAÇÃO",
    [
        "Início",
        "Painel Ambiental",
        "Mapa de Coleta",
        "Registro de Ocorrências",
        "Pescadores",
        "Empresas",
        "Oportunidades de Coleta",
        "WhatsApp — Rede de Coletores"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Baía de Guanabara • RJ")



# PÁGINA INICIAL
if pagina == "Início":

    st.markdown("""
    <style>
    .eco-hero {
        background: linear-gradient(115deg, #062b3b 0%, #075b61 55%, #078b78 100%);
        padding: 42px;
        border-radius: 22px;
        color: white;
        position: relative;
        overflow: hidden;
        margin-bottom: 28px;
        border: 1px solid rgba(255,255,255,0.12);
    }
    .eco-kicker {
        color: #8ff0d0;
        font-size: 12px;
        font-weight: 800;
        letter-spacing: 2px;
        text-transform: uppercase;
    }
    .eco-hero h1 {
        color: white;
        font-size:  fifty;
        font-size: 50px;
        font-weight: 850;
        letter-spacing: -2px;
        margin: 18px 0 12px 0;
    }
    .eco-hero p {
        color: #d7eeeb;
        font-size: 17px;
        line-height: 1.7;
        max-width: 650px;
    }
    .eco-orb {
        background: rgba(255,255,255,0.10);
        border: 1px solid rgba(255,255,255,0.20);
        border-radius: 18px;
        padding: 22px;
        margin-top: 12px;
        backdrop-filter: blur(8px);
    }
    .eco-orb .big {
        font-size: 38px;
        font-weight: 800;
        color: #8ff0d0;
    }
    .eco-orb .small {
        color: #d7eeeb;
        font-size: 13px;
    }
    .eco-section {
        color: #123b48;
        font-size: 25px;
        font-weight: 800;
        margin: 28px 0 8px 0;
    }
    .eco-subtitle {
        color: #66808a;
        font-size: 14px;
        margin-bottom: 18px;
    }
    .eco-card {
        background: linear-gradient(145deg, #ffffff, #f0f8f7);
        border: 1px solid #dcebe8;
        border-radius: 17px;
        padding: 23px;
        min-height: 190px;
        box-shadow: 0 5px 18px rgba(8,55,65,0.06);
    }
    .eco-icon {
        font-size: 29px;
        margin-bottom: 15px;
    }
    .eco-card h3 {
        color: #075b61;
        font-size: 18px;
        margin-bottom: 9px;
    }
    .eco-card p {
        color: #617781;
        font-size: 13px;
        line-height: 1.6;
    }
    .eco-impact {
        background: #e5f5f1;
        border: 1px solid #c5e8dc;
        border-radius: 17px;
        padding: 24px;
        margin-top: 24px;
    }
    .eco-impact h3 {
        color: #075b61;
        font-size: 20px;
    }
    .eco-impact p {
        color: #365c60;
        line-height: 1.7;
        margin-bottom: 0;
    }
    .eco-footer {
        text-align: center;
        color: #81969b;
        font-size: 12px;
        padding: 25px 0 5px 0;
    }
    </style>
    """, unsafe_allow_html=True)

    # BANNER PRINCIPAL
    st.markdown("""
    <div class="eco-hero">
        <div class="eco-kicker">
            INOVAÇÃO • ECONOMIA AZUL • INTELIGÊNCIA AMBIENTAL
        </div>
        <h1>EcoFluxo<span style="color:#8ff0d0;">.</span></h1>
        <p style="font-size:21px; font-weight:600; color:white;">
            O futuro da recuperação ambiental começa com conexão.
        </p>
        <p>
            Uma plataforma inteligente que conecta informações,
            regiões prioritárias e oportunidades de coleta para
            contribuir com a recuperação da Baía de Guanabara.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # APRESENTAÇÃO
    st.markdown("""
    <div class="eco-section">Tecnologia que transforma informação em ação</div>
    <div class="eco-subtitle">
        Conheça os pilares que conectam o EcoFluxo à economia azul.
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div class="eco-card">
            <div class="eco-icon">🌊</div>
            <h3>Monitoramento ambiental</h3>
            <p>
                Registro de ocorrências e identificação de
                regiões que precisam de atenção ambiental.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="eco-card">
            <div class="eco-icon">📊</div>
            <h3>Inteligência de dados</h3>
            <p>
                Indicadores, análise de resíduos e classificação
                de prioridades para apoiar decisões.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="eco-card">
            <div class="eco-icon">🤝</div>
            <h3>Rede de oportunidades</h3>
            <p>
                Conexão entre coletores, pescadores e empresas
                para incentivar a destinação de resíduos.
            </p>
        </div>
        """, unsafe_allow_html=True)

    # PROPÓSITO
    st.markdown("""
    <div class="eco-impact">
        <h3>🌱 Nosso compromisso com a Baía de Guanabara</h3>
        <p>
            Acreditamos que a tecnologia pode aproximar pessoas,
            fortalecer iniciativas locais e tornar a gestão de
            resíduos mais inteligente. O EcoFluxo propõe uma
            nova maneira de conectar desafios ambientais
            a oportunidades de transformação.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="eco-footer">
        ECOFLUXO • INOVAHACK • TECNOLOGIA A FAVOR DO OCEANO
    </div>
    """, unsafe_allow_html=True)


# PAINEL AMBIENTAL

# PAINEL AMBIENTAL
elif pagina == "Painel Ambiental":

    st.title("Painel Ambiental")
    st.caption("Panorama demonstrativo dos resíduos na Baía de Guanabara")

    st.caption(
    "Indicadores calculados a partir das ocorrências registradas no sistema."
)
    
    # INDICADORES DINAMICOS

    st.subheader("Indicadores gerais")

    ocorrencias = listar_ocorrencias()

    if not ocorrencias.empty:

        total_ocorrencias = len(ocorrencias)

        total_locais = ocorrencias["local"].nunique()

        tipos = ocorrencias["tipo"].fillna(
            "Não informado"
        ).astype(str)

        tipo_principal = tipos.mode().iloc[0]

        total_plastico = tipos.str.contains(
            "plást",
            case=False,
            na=False
        ).sum()

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Ocorrências registradas",
            total_ocorrencias
        )

        col2.metric(
            "Locais identificados",
            total_locais
        )

        col3.metric(
            "Resíduo mais encontrado",
            tipo_principal
        )

        col4.metric(
            "Ocorrências de plástico",
            int(total_plastico)
        )

        st.divider()

        # GRAFICOS DINAMICOS

        st.subheader("Distribuição dos resíduos")

        dados_grafico = (
            tipos.value_counts()
            .rename_axis("Tipo de resíduo")
            .reset_index(name="Ocorrências")
        )

        col_grafico1, col_grafico2 = st.columns(2)

        with col_grafico1:

            grafico = px.bar(
                dados_grafico,
                x="Tipo de resíduo",
                y="Ocorrências",
                title="Ocorrências por tipo de resíduo"
            )

            st.plotly_chart(
                grafico,
                use_container_width=True
            )

        with col_grafico2:

            pizza = px.pie(
                dados_grafico,
                names="Tipo de resíduo",
                values="Ocorrências",
                title="Participação por material",
                hole=0.45
            )

            st.plotly_chart(
                pizza,
                use_container_width=True
            )

    else:

        st.info(
            "Ainda não existem ocorrências registradas no sistema."
        )

    st.divider()


       # INFORMAÇÕES REGIONAIS
    st.subheader("Regiões prioritárias")

    if not ocorrencias.empty:

        dados_regioes = ocorrencias.copy()

        dados_regioes["quantidade_kg"] = (
            pd.to_numeric(
                dados_regioes["quantidade_kg"],
                errors="coerce"
            ).fillna(0)
        )

        dados_regioes["pontuacao"] = (
            pd.to_numeric(
                dados_regioes["pontuacao"],
                errors="coerce"
            ).fillna(0)
        )

        regioes = (
            dados_regioes.groupby("local")
            .agg(
                **{
                    "Ocorrências": ("id", "count"),
                    "Resíduos estimados (kg)": ("quantidade_kg", "sum"),
                    "Maior pontuação": ("pontuacao", "max")
                }
            )
            .reset_index()
        )

        regioes["Prioridade"] = regioes["Maior pontuação"].apply(
            lambda pontos: (
                "Alta" if pontos >= 10
                else "Média" if pontos >= 6
                else "Baixa"
            )
        )

        regioes = regioes.drop(columns=["Maior pontuação"])

        st.dataframe(
            regioes,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("Ainda não existem regiões com ocorrências registradas.")





# MAPA DE COLETA
elif pagina == "Mapa de Coleta":

    st.title("Mapa Interativo de Coleta")
    st.caption("Regiões prioritárias da Baía de Guanabara")

    st.warning(
        "Mapa demonstrativo: pontos, volumes e prioridades são simulados."
    )

    pontos = [
        {
            "nome": "Jurujuba",
            "lat": -22.934436,
            "lon": -43.112942,
            "volume": "2.500 kg",
            "prioridade": "Alta"
        },
        {
            "nome": "Ilha do Governador",
            "lat": -22.815,
            "lon": -43.205,
            "volume": "3.200 kg",
            "prioridade": "Alta"
        },
        {
            "nome": "Magé",
            "lat": -22.655,
            "lon": -43.040,
            "volume": "1.800 kg",
            "prioridade": "Média"
        },
        {
            "nome": "São Gonçalo",
            "lat": -22.825,
            "lon": -43.020,
            "volume": "2.100 kg",
            "prioridade": "Média"
        },

    {
        "nome": "Icaraí - Niterói",
        "lat": -22.9105, "lon": -43.1130,
        "volume": "1.900 kg", "prioridade": "Alta"
    },
    {
        "nome": "Charitas - Niterói",
        "lat": -22.930833, "lon": -43.098611,
        "volume": "1.600 kg", "prioridade": "Média"
    },
    {
        "nome": "São Francisco - Niterói",
        "lat": -22.9212, "lon": -43.0970,
        "volume": "2.100 kg", "prioridade": "Alta"
    },
    { 
        "nome": "Boa Viagem - Niterói",
        "lat": -22.9083,
        "lon": -43.1292,
        "volume": "1.400 kg",
        "prioridade": "Média"
    },
    {
        "nome": "Ingá - Niterói",
        "lat": -22.9058,
        "lon": -43.1220,
        "volume": "1.700 kg",
        "prioridade": "Alta"
    },
    {
        "nome": "Centro - Niterói",
        "lat": -22.8945,
        "lon": -43.1270,
        "volume": "2.300 kg",
        "prioridade": "Alta"
    },
    {
          "nome": "Ponta da Areia - Niterói",
          "lat": -22.8835,
          "lon": -43.1380,
          "volume": "1.800 kg",
          "prioridade": "Média"
    }

    ]

    mapa = folium.Map(
        location=[-22.82, -43.10],
        zoom_start=10,
        tiles="OpenStreetMap"
    )

    for ponto in pontos:

        cor = (
            "red"
            if ponto["prioridade"] == "Alta"
            else "orange"
        )

        folium.Marker(
            location=[ponto["lat"], ponto["lon"]],
            popup=f"""
            <b>{ponto['nome']}</b><br>
            Volume: {ponto['volume']}<br>
            Prioridade: {ponto['prioridade']}
            """,
            tooltip=ponto["nome"],
            icon=folium.Icon(
                color=cor,
                icon="recycle",
                prefix="fa"
            )
        ).add_to(mapa)


    
    
    ocorrencias_mapa = listar_ocorrencias()

    if not ocorrencias_mapa.empty:

        grupos = {}

        ordem_prioridade = {
            "Alta": 3,
            "Média": 2,
            "Baixa": 1,
            "Não classificada": 0
        }

        cores = {
            "Alta": "red",
            "Média": "orange",
            "Baixa": "green",
            "Não classificada": "gray"
        }

        for _, ocorrencia in ocorrencias_mapa.iterrows():

            local_registrado = str(
                ocorrencia["local"]
            ).lower()

            local_registrado = unicodedata.normalize(
                "NFKD", local_registrado
            ).encode("ASCII", "ignore").decode("ascii")

            for ponto in pontos:

                nome_ponto = ponto["nome"].lower()

                nome_ponto = unicodedata.normalize(
                    "NFKD", nome_ponto
                ).encode("ASCII", "ignore").decode("ascii")

                if (
                    local_registrado in nome_ponto
                    or nome_ponto in local_registrado
                ):

                    nome = ponto["nome"]

                    if nome not in grupos:
                        grupos[nome] = {
                            "ponto": ponto,
                            "ocorrencias": []
                        }

                    grupos[nome]["ocorrencias"].append(
                        ocorrencia
                    )

                    break

        for nome, grupo in grupos.items():

            registros = grupo["ocorrencias"]
            ponto = grupo["ponto"]

            prioridade = max(
                [str(r["prioridade"]) for r in registros],
                key=lambda p: ordem_prioridade.get(p, 0)
            )

            cor = cores.get(prioridade, "gray")

            detalhes = ""

            
            for registro in registros:

                quantidade = registro["quantidade_kg"]

                if pd.isna(quantidade):
                    quantidade_texto = "Não informada"
                else:
                    quantidade_texto = f"{quantidade} kg"

                detalhes += f"""

                <hr>
                <b>Resíduo:</b> {registro['tipo']}<br>
                <b>Quantidade:</b> {quantidade_texto}<br>
                <b>Prioridade:</b> {registro['prioridade']}<br>
                <b>Pontuação:</b> {registro['pontuacao']}<br>
                <b>Descrição:</b> {registro['descricao']}<br>
                <b>Data:</b> {registro['data_registro']}<br>
                """

            folium.Marker(
                location=[
                    ponto["lat"],
                    ponto["lon"]
                ],
                popup=folium.Popup(
                    f"""
                    <b>{nome}</b><br>
                    <b>Total de ocorrências:</b> {len(registros)}
                    {detalhes}
                    """,
                    max_width=350
                ),
                tooltip=f"{nome}: {len(registros)} ocorrência(s) - {prioridade}",
                icon=folium.Icon(
                    color=cor,
                    icon="info-sign"
                )
            ).add_to(mapa)



    st_folium(
        mapa,
        width=None,
        height=550,
        use_container_width=True
    )

    st.subheader("Ocorrências registradas")

    ocorrencias_mapa = listar_ocorrencias()

    if not ocorrencias_mapa.empty:

        for _, ocorrencia in ocorrencias_mapa.iterrows():

            with st.expander(
                f"{ocorrencia['local']} - {ocorrencia['tipo']}"
            ):

                st.write(
                    f"Descrição: {ocorrencia['descricao']}"
                )

                st.caption(
                    f"Data: {ocorrencia['data_registro']}"
                )

    else:
        st.info("Nenhuma ocorrência registrada ainda.")

elif pagina == "Registro de Ocorrências":

    st.title("Registro de Ocorrências")

    st.title("Registro de Ocorrências")

    with st.form("ocorrencia"):

        local = st.text_input("Local da ocorrência")

        tipo = st.selectbox(
            "Tipo de resíduo",
            ["Plástico", "Metal", "Vidro", "Óleo", "Outros"]
        )
        quantidade_kg = st.number_input(
    "Quantidade estimada de resíduos (kg)",
    min_value=0.1,
    value=10.0,
    step=1.0
)

        descricao = st.text_area("Descrição")

        foto = st.file_uploader(
            "Fotografia",
            type=["jpg", "jpeg", "png"]
        )

        enviar = st.form_submit_button("Registrar ocorrência")

       

        if enviar:
            if local and descricao:
                salvar_ocorrencia(
    local,
    tipo,
    descricao,
    quantidade_kg
)
                st.success("Ocorrência registrada com sucesso no banco de dados!")
            else:
                st.error("Preencha o local e a descrição.")


    st.divider()

    st.subheader("Histórico de Ocorrências")

    ocorrencias = listar_ocorrencias()

    
    if not ocorrencias.empty:

        col1, col2 = st.columns(2)

        with col1:
            busca_local = st.text_input("Buscar por local")

        with col2:
            tipos = ["Todos"] + sorted(
                ocorrencias["tipo"].dropna().unique().tolist()
            )
            filtro_tipo = st.selectbox(
                "Filtrar por tipo de resíduo",
                tipos
            )

        filtradas = ocorrencias.copy()

        if busca_local:
            filtradas = filtradas[
                filtradas["local"].str.contains(
                    busca_local,
                    case=False,
                    na=False
                )
            ]

        if filtro_tipo != "Todos":
            filtradas = filtradas[
                filtradas["tipo"] == filtro_tipo
            ]

       
        st.dataframe(
            filtradas[
                [
                    "id",
                    "local",
                    "tipo",
                    "quantidade_kg",
                    "prioridade",
                    "pontuacao",
                    "descricao",
                    "data_registro"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            f"{len(filtradas)} ocorrência(s) encontrada(s)."
        )
    else:
        st.info("Nenhuma ocorrência registrada ainda.")


# PESCADORES
elif pagina == "Pescadores":

    st.title("Área dos Pescadores")
    st.write("Cadastro e acompanhamento dos profissionais.")

    with st.form("cadastro_pescador"):
        nome = st.text_input("Nome do pescador")
        telefone = st.text_input("WhatsApp")
        regiao = st.text_input("Região de atuação")          

        salvar = st.form_submit_button("Cadastrar pescador")

        if salvar:
            if nome and telefone:
                st.success(f"Pescador {nome} cadastrado na demonstração.")
            else:
                st.error("Preencha nome e telefone.")

# EMPRESAS
elif pagina == "Empresas":

    st.title("Área das Empresas")

    with st.form("cadastro_empresa"):
        empresa = st.text_input("Nome da empresa")
        cnpj = st.text_input("CNPJ")
        contato = st.text_input("Responsável")

        salvar = st.form_submit_button("Cadastrar empresa")

        if salvar:
            if empresa and contato:
                st.success(f"Empresa {empresa} cadastrada na demonstração.")
            else:
                st.error("Preencha os campos obrigatórios.")

# OPORTUNIDADES
elif pagina == "Oportunidades de Coleta":

    st.title("Oportunidades de Coleta")

    st.info("Oportunidade de coleta para demonstração do MVP.")

    regiao_op = "Niterói"
    residuo_op = "Plástico"

    st.subheader("Ponto disponível para coleta")
    st.write("📍 Região: Niterói")
    st.write("♻️ Resíduo: Plástico")
    st.write("♻️ Volume estimado: 80 kg")
    st.write("⏱️ Tempo estimado: 2 horas")
    st.write("💰 Ganho estimado: R$ 120,00")

    conexao = sqlite3.connect("ecofluxo.db")

    coletores_compativeis = pd.read_sql_query("""
        SELECT nome, telefone, regiao, residuos
        FROM coletores
        WHERE regiao = ?
        AND residuos LIKE ?
    """, conexao, params=(regiao_op, "%Plástico%"))

    conexao.close()

    st.subheader("Coletores compatíveis")

    if not coletores_compativeis.empty:
        st.success(
            f"{len(coletores_compativeis)} coletor(es) compatível(is) encontrado(s)."
        )

        for i, coletor in coletores_compativeis.iterrows():
            st.write(f"👤 {coletor['nome']} — {coletor['regiao']}")

            if st.button("Simular envio pelo WhatsApp", key=f"whatsapp_{i}"):
                st.success(
                    f"Notificação demonstrativa preparada para {coletor['nome']}!"
                )

    else:
        st.warning("Nenhum coletor compatível encontrado.")

    if st.button("Simular aceite da coleta"):
        st.success("Demonstração: oportunidade aceita!")
elif pagina == "WhatsApp — Rede de Coletores":

    st.title("📲 EcoFluxo Conecta")

    st.caption("Rede inteligente de comunicação entre o EcoFluxo e os coletores da Baía de Guanabara.")

    st.info(
        "Esta é uma simulação demonstrativa de como funcionará "
        "a integração com o WhatsApp. Nenhuma mensagem real será enviada."
    )

    st.subheader("Central de comunicação")

    st.subheader("👥 Cadastro de coletores")

    if "coletores_demo" not in st.session_state:
        st.session_state.coletores_demo = []

    with st.form("form_coletor"):

        nome = st.text_input("Nome do coletor")

        telefone = st.text_input("Telefone (fictício para demonstração)")

        regiao = st.selectbox(
            "Região de atuação",
            ["Niterói", "Ilha do Governador", "Jurujuba", "Magé", "São Gonçalo"]
        )

        residuos = st.multiselect(
            "Tipos de resíduos que consegue recolher",
            ["Plástico", "Óleo", "Metal", "Vidro", "Outros"]
        )

        cadastrar = st.form_submit_button("Cadastrar coletor")

        if cadastrar:
            if nome.strip() and telefone.strip() and residuos:

                conexao = sqlite3.connect("ecofluxo.db")
            cursor = conexao.cursor()

            cursor.execute("""
                INSERT INTO coletores (nome, telefone, regiao, residuos)
                VALUES (?, ?, ?, ?)
            """, (nome, telefone, regiao, ", ".join(residuos)))

            conexao.commit()
            conexao.close()

            st.success("Coletor salvo permanentemente no banco de dados!")

        else:
            st.warning("Preencha todos os campos.")

    st.subheader("Coletores cadastrados")

    conexao = sqlite3.connect("ecofluxo.db")
       
    df_coletores = pd.read_sql_query("""
    SELECT
        nome AS Nome,
        telefone AS Telefone,
        regiao AS Região,
        residuos AS Resíduos
    FROM coletores
""", conexao)

    conexao.close()

    if not df_coletores.empty:
        st.dataframe(
            df_coletores,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("Nenhum coletor cadastrado ainda.")
    st.divider()

    st.subheader("📢 Divulgar oportunidade de coleta")

    with st.form("form_oportunidade"):

        regiao_op = st.selectbox(
            "Região da coleta",
            ["Niterói", "Ilha do Governador", "Jurujuba", "Magé", "São Gonçalo"]
        )

        residuo_op = st.selectbox(
            "Tipo de resíduo",
            ["Plástico", "Óleo", "Metal", "Vidro", "Outros"]
        )

        quantidade_op = st.number_input(
            "Quantidade estimada (kg)",
            min_value=1.0,
            value=150.0
        )

        prioridade_op = st.selectbox(
            "Prioridade",
            ["Alta", "Média", "Baixa"]
        )

        gerar = st.form_submit_button("Gerar notificação demonstrativa")

    if gerar:
        conexao = sqlite3.connect("ecofluxo.db")
        cursor = conexao.cursor()

        cursor.execute("""
            SELECT nome, telefone, regiao, residuos
            FROM coletores
            WHERE regiao = ?
        """, (regiao_op,))

        registros = cursor.fetchall()
        conexao.close()

        compativeis = [
            {
                "Nome": registro[0],
                "Telefone": registro[1],
                "Região": registro[2],
                "Resíduos": registro[3]
            }
            for registro in registros
            if residuo_op in registro[3].split(", ")
        ]

               
        st.session_state.oportunidade_demo = {
            "regiao": regiao_op,
            "residuo": residuo_op,
            "quantidade": quantidade_op,
            "prioridade": prioridade_op,
            "coletores": compativeis,
            "respostas": {}
        }

    if "oportunidade_demo" in st.session_state:

        oportunidade = st.session_state.oportunidade_demo

        st.divider()
        st.subheader("📱 Prévia da mensagem pelo WhatsApp")

        with st.chat_message("assistant"):
            st.markdown(
                f"""
                **🌱 EcoFluxo Conecta**

                Olá! Temos uma nova oportunidade de coleta para você!

                📍 **Região:** {oportunidade['regiao']}

                ♻️ **Resíduo:** {oportunidade['residuo']}

                ⚖️ **Quantidade:** {oportunidade['quantidade']} kg

                🚨 **Prioridade:** {oportunidade['prioridade']}

                Você tem interesse em realizar essa coleta?
                """
            )

        if oportunidade["coletores"]:

            st.write("Coletores compatíveis encontrados:")

            for i, coletor in enumerate(oportunidade["coletores"]):

                st.write(f"👤 {coletor['Nome']}")

                col1, col2 = st.columns(2)

                with col1:
                    if st.button("Aceitar", key=f"aceitar_{i}"):
                        oportunidade["respostas"][coletor["Nome"]] = "Aceitou"

                with col2:
                    if st.button("Recusar", key=f"recusar_{i}"):
                        oportunidade["respostas"][coletor["Nome"]] = "Recusou"

                resposta = oportunidade["respostas"].get(coletor["Nome"])

    if resposta == "Aceitou":
                       st.success(f"✅ Coleta aceita por {coletor['Nome']}!")
                       st.metric("Status da coleta", "ACEITA")

    elif resposta == "Recusou":
                    st.warning(f"❌ Coleta recusada por {coletor['Nome']}.")
                    st.metric("Status da coleta", "RECUSADA")
    else:
                    st.warning(
                "Nenhum coletor cadastrado atende a essa região e tipo de resíduo."
            )