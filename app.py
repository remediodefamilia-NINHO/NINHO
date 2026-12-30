import calendar
from datetime import date, datetime
import os
import re
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="NINHO · a dor começa e acaba na família",
    page_icon="🪺",
    layout="wide",
)

# --- ESTILO EDITORIAL ORGÂNICO ---
st.markdown(
    """
    <style>
        .stApp {
            background-color: #F4F1EC;
            color: #3A3531;
        }
        .ninho-header {
            text-align: center;
            padding: 0.5rem 0 1rem 0;
        }
        .ninho-sub {
            font-style: italic;
            letter-spacing: 0.14em;
            text-transform: uppercase;
            font-size: 0.8rem;
            color: #6B625A;
        }
        .ninho-title {
            font-family: Georgia, "Times New Roman", serif;
            font-size: 2.6rem;
            letter-spacing: 0.08em;
            color: #2E2A27;
            margin: 0.15rem 0;
        }
        .card-box {
            background-color: #FAF8F5;
            border: 1px solid #DFD8CE;
            border-radius: 14px;
            padding: 1.25rem;
            margin-bottom: 1rem;
        }
        .comentario-box {
            background-color: #FAF8F5;
            border-left: 3px solid #8FB0B5;
            border-radius: 8px;
            padding: 0.75rem 1rem;
            margin-bottom: 0.6rem;
        }
        .badge-aberto {
            display: inline-block;
            background-color: #DCE7DC;
            color: #264227;
            padding: 0.2rem 0.65rem;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 600;
        }
        .badge-bloqueado {
            display: inline-block;
            background-color: #ECE5DC;
            color: #6B5E51;
            padding: 0.2rem 0.65rem;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 600;
        }
        .badge-fechado {
            display: inline-block;
            background-color: #EAD8D5;
            color: #632C26;
            padding: 0.2rem 0.65rem;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 600;
        }
        div[data-testid="stVideo"] {
            max-width: 520px;
        }
        @media (max-width: 768px) {
            .ninho-title {
                font-size: 1.8rem !important;
            }
            iframe[title="streamlit_components_v1.html"] {
                height: 300px !important;
            }
            div[data-testid="stVideo"] {
                max-width: 100%;
            }
            div[data-testid="stVideo"] iframe,
            div[data-testid="stVideo"] video {
                max-height: 220px !important;
            }
        }
    </style>
    """,
    unsafe_allow_html=True,
)


def ultimo_dia_do_mes(ano: int, mes: int) -> date:
    """Devolve o último dia do calendário para um dado ano e mês."""
    ultimo_dia = calendar.monthrange(ano, mes)[1]
    return date(ano, mes, ultimo_dia)


def extrair_id_drive(url: str) -> str | None:
    """Extrai o ID de um ficheiro do Google Drive a partir do link de partilha."""
    if not url:
        return None
    padroes = [
        r"/file/d/([a-zA-Z0-9_-]+)",
        r"id=([a-zA-Z0-9_-]+)",
    ]
    for padrao in padroes:
        match = re.search(padrao, url)
        if match:
            return match.group(1)
    return None


def link_stream_drive(url: str) -> str:
    """Converte um link de partilha do Google Drive num URL direto para áudio/vídeo/PDF."""
    file_id = extrair_id_drive(url)
    if file_id:
        return f"https://drive.google.com/uc?export=download&id={file_id}"
    return url


def link_preview_drive(url: str) -> str:
    """Converte um link do Google Drive para pré-visualização no navegador."""
    file_id = extrair_id_drive(url)
    if file_id:
        return f"https://drive.google.com/file/d/{file_id}/preview"
    return url


@st.cache_resource
def obter_mural_comentarios() -> dict[int, list[dict]]:
    """Armazena os comentários em memória partilhada enquanto o servidor estiver ativo."""
    return {m_num: [] for m_num in range(1, 13)}


# --- 1. AUTENTICAÇÃO SIMPLES PARA CLIENTES TESTE ---
SENHA_GRUPO_TESTE = "ninho2026"

if "autenticado" not in st.session_state:
    st.session_state.autenticado = False

if not st.session_state.autenticado:
    col_l, col_m, col_r = st.columns([1, 1.4, 1])
    with col_m:
        st.markdown(
            """
            <div class="ninho-header">
                <div class="ninho-sub">Programa · Remédio de Família</div>
                <div class="ninho-title">NINHO</div>
                <p style="color:#5E564F; font-size:0.95rem;">
                    Espaço de teste para famílias convidadas
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        with st.container(border=True):
            senha = st.text_input(
                "Palavra-passe de acesso",
                type="password",
                placeholder="Introduza a chave do grupo piloto",
            )
            if st.button("Entrar no Ninho", use_container_width=True):
                if senha.strip() == SENHA_GRUPO_TESTE:
                    st.session_state.autenticado = True
                    st.rerun()
                else:
                    st.error("Palavra-passe incorreta. Verifique com a facilitadora.")
    st.stop()

# --- 2. DATA ATIVA ---
data_ativa = date.today()

# --- 3. VÍDEOS DE BOAS-VINDAS ---
VIDEOS_BOAS_VINDAS = [
    {
        "titulo": "Bem Vindas ao NINHO!",
        "descricao": "Chegaste ao Ninho! Aqui podes encontrar as primeiras orientações para te deliciares com o NINHO!",
        "video_url": "https://youtu.be/F6oDffRsQqo",
    },
    {
        "titulo": "Como funciona o NINHO?",
        "descricao": "Como navegar no NINHO, nos temas mensais, nos projetos trimestrais e na mentoria.",
        "video_url": "https://youtu.be/izXft3EeRk8",
    },
]

# --- 4. DADOS DOS 12 MESES (ABERTURA SEMPRE NO DIA 1) ---
MESES = [
    {
        "num": 1,
        "tema": "LAR",
        "trimestre": "COMO É QUE O ESPAÇO NOS SERVE",
        "abre_em": date(2026, 11, 1),
        "resumo": "Criar um Lar - Raizes e Asas.",
        "audio": "conteudos/mes_01_lar.mp3",
        "audio_url": "https://youtu.be/_35gH9pZao4",
        "pdf": "conteudos/mes_01_lar.pdf",
        "pdf_url": "https://drive.google.com/file/d/15YnG0VENNH1IeHZ3vSgLDtOo-TbGDxjw/view?usp=drive_link",
        "video": "",
    },
    {
        "num": 2,
        "tema": "ENVOLVENTE",
        "trimestre": "COMO É QUE O ESPAÇO NOS SERVE",
        "abre_em": date(2026, 12, 1),
        "resumo": "Observar o ambiente que rodeia a casa, a luz, os sons e os estímulos do quotidiano.",
        "audio": "conteudos/mes_02_envolvente.mp3",
        "audio_url": "https://youtu.be/Ur_83AGeCM4",
        "pdf": "conteudos/mes_02_envolvente.pdf",
        "pdf_url": "https://drive.google.com/file/d/1jf5IS4mkvWwybkp_jQWngaBKJcsmh93x/view?usp=drive_link",
        "video": "",
    },
    {
        "num": 3,
        "tema": "PERTENÇA",
        "trimestre": "COMO É QUE O ESPAÇO NOS SERVE",
        "abre_em": date(2027, 1, 1),
        "resumo": "Pertencer, tem lugar à mesa.",
        "audio": "conteudos/mes_03_pertenca.mp3",
        "audio_url": "https://youtu.be/suXney1xsVY",
        "pdf": "conteudos/mes_03_pertenca.pdf",
        "pdf_url": "",
        "video": "",
    },
    {
        "num": 4,
        "tema": "RITMOS",
        "trimestre": "COMO É QUE O TEMPO NOS SERVE",
        "abre_em": date(2027, 2, 1),
        "resumo": "Encontrar cadências naturais entre movimento e pausa ao longo do dia e da semana.",
        "audio": "conteudos/mes_04_ritmos.mp3",
        "audio_url": "",
        "pdf": "conteudos/mes_04_ritmos.pdf",
        "pdf_url": "",
        "video": "",
    },
    {
        "num": 5,
        "tema": "RITUAIS",
        "trimestre": "COMO É QUE O TEMPO NOS SERVE",
        "abre_em": date(2027, 3, 1),
        "resumo": "Pequenos gestos repetidos que dão previsibilidade, segurança e ligação afetiva.",
        "audio": "conteudos/mes_05_rituais.mp3",
        "audio_url": "",
        "pdf": "conteudos/mes_05_rituais.pdf",
        "pdf_url": "",
        "video": "",
    },
    {
        "num": 6,
        "tema": "CAPACIDADE",
        "trimestre": "COMO É QUE O TEMPO NOS SERVE",
        "abre_em": date(2027, 4, 1),
        "resumo": "Ajustar expectativas ao tempo real da família e reconhecer o que cabe em cada fase.",
        "audio": "conteudos/mes_06_capacidade.mp3",
        "audio_url": "",
        "pdf": "conteudos/mes_06_capacidade.pdf",
        "pdf_url": "",
        "video": "",
    },
    {
        "num": 7,
        "tema": "LAÇOS",
        "trimestre": "COMO É QUE A ENERGIA NOS SERVE",
        "abre_em": date(2027, 5, 1),
        "resumo": "Cuidar dos vínculos entre adultos e crianças, irmãos e rede próxima sem desgaste.",
        "audio": "conteudos/mes_07_lacos.mp3",
        "audio_url": "",
        "pdf": "conteudos/mes_07_lacos.pdf",
        "pdf_url": "",
        "video": "",
    },
    {
        "num": 8,
        "tema": "DESCANSO",
        "trimestre": "COMO É QUE A ENERGIA NOS SERVE",
        "abre_em": date(2027, 6, 1),
        "resumo": "Recuperar energia verdadeira — não apenas parar de fazer, mas repor vitalidade.",
        "audio": "conteudos/mes_08_descanso.mp3",
        "audio_url": "",
        "pdf": "conteudos/mes_08_descanso.pdf",
        "pdf_url": "",
        "video": "",
    },
    {
        "num": 9,
        "tema": "CRIATIVIDADE",
        "trimestre": "COMO É QUE A ENERGIA NOS SERVE",
        "abre_em": date(2027, 7, 1),
        "resumo": "Abrir espaço para o jogo livre, a imaginação e soluções vivas no dia a dia.",
        "audio": "conteudos/mes_09_criatividade.mp3",
        "audio_url": "",
        "pdf": "conteudos/mes_09_criatividade.pdf",
        "pdf_url": "",
        "video": "",
    },
    {
        "num": 10,
        "tema": "RESILIÊNCIA",
        "trimestre": "COMO É QUE EVOLUÍMOS JUNTOS",
        "abre_em": date(2027, 8, 1),
        "resumo": "Atravessar tempestades, frustrações e mudanças sem perder a bússola relacional.",
        "audio": "conteudos/mes_10_resiliencia.mp3",
        "audio_url": "",
        "pdf": "conteudos/mes_10_resiliencia.pdf",
        "pdf_url": "",
        "video": "",
    },
    {
        "num": 11,
        "tema": "CARÁCTER",
        "trimestre": "COMO É QUE EVOLUÍMOS JUNTOS",
        "abre_em": date(2027, 9, 1),
        "resumo": "Acompanhar a formação da integridade, empatia e responsabilidade em cada criança.",
        "audio": "conteudos/mes_11_caracter.mp3",
        "audio_url": "",
        "pdf": "conteudos/mes_11_caracter.pdf",
        "pdf_url": "",
        "video": "",
    },
    {
        "num": 12,
        "tema": "LEGADO",
        "trimestre": "COMO É QUE EVOLUÍMOS JUNTOS",
        "abre_em": date(2027, 10, 1),
        "resumo": "Integrar o caminho percorrido no ano e definir o que fica como semente para o futuro.",
        "audio": "conteudos/mes_12_legado.mp3",
        "audio_url": "",
        "pdf": "conteudos/mes_12_legado.pdf",
        "pdf_url": "",
        "video": "",
    },
]

# --- 5. PROJETOS SAZONAIS / TRIMESTRAIS (CHECKLIST POR SEMANAS E POR DIAS) ---
PROJETOS_SAZONAIS = {
    "COMO É QUE O ESPAÇO NOS SERVE": {
        "meses": "Meses 1 a 3 · Projeto Espaço: Refúgio de brincadeira independente",
        "abre_em": date(2026, 11, 1),
        "fecha_em": ultimo_dia_do_mes(2027, 1),
        "proposta": (
            "Vamos criar um Refúgio!! A tua casa tem o poder de ser o teu co-parente. "
            "Pensa nos dias mais caóticos, de pandemias, apagões, tempestades, teletrabalho, doença, "
            "fins de semana presos em casa! Imagina se a tua casa trabalhar contigo, para ti, para os teus filhos, "
            "a sua criatividade, a sua concentração, o seu aborrecimento.\n\n"
            "Este é um projeto para desenvolver entre 15 de janeiro e 31 de março, durante a Estação Espaço! "
            "Nestas 11 semanas vais tornar-te uma designer do espaço de infância, configurar as 5 zonas cruciais "
            "de brincadeira independente e transformar o teu espaço num refúgio que estimula a brincadeira. "
            "Não estamos a falar de remodelações dispendiosas — trata-se de usar o que já tens para 'Criar um Refúgio'.\n\n"
            "É por isso fundamental pensarmos na forma como organizamos o espaço onde as crianças vivem e brincam. "
            "Uma das formas mais eficazes de o fazer é dividindo a casa por zonas. Existem 5 zonas de brincadeira independente:\n"
            "1) ZONA DE IMAGINAÇÃO - Construir, Criar, Fingir (Faz de Conta);\n"
            "2) ZONA DA CONFUSÃO (ou SUJA, que na realidade é Sensorial!) - Criar, Expressar, Trabalhar Manualmente;\n"
            "3) ZONA DE MOVIMENTO - Mexer o corpo - Esticar, Equilibrar, Girar;\n"
            "4) ZONA DE SILÊNCIO - Descansar, Ler, Regular;\n"
            "5) ZONA DE FOCO - Experimentar, Estudar, Explorar.\n\n"
            "Usa este mapa construído dia a dia, semana a semana, para acompanhares o teu progresso ao longo do projeto "
            "do teu lar! Não precisas de ser rígida com os dias e as semanas. São sugestões para chegares ao teu destino "
            "de criares um Refúgio. Mas és tu que podes determinar as paragens e o caminho! "
            "Vamos começar! Está na hora de vestires o teu chapéu de designer!"
        ),
        "video_url": "",
        "audio_url": "https://youtu.be/cOkBFm2woH8",
        "pdf_url": "",
        "semanas": [
            {
                "semana": "Semana 1 · Observação (sugestão: de 15 a 21 de novembro)",
                "resumo_semana": (
                    "Esta primeira semana é para reservares um momento para ti, consultares o guia e áudio, "
                    "começares a simplificar e seres honesta contigo própria sobre como está o jogo autónomo "
                    "dos teus miúdos neste momento — e onde gostarias que estivesse. "
                    "Sem pressão, sem perfeição. Apenas presença e descobrires como a brincadeira independente "
                    "se encaixa nos teus valores."
                ),
                "dias": [
                    {
                        "dia": "Dia 1",
                        "tarefa": (
                            "#Antes - Antes de começares a fazer alterações físicas em casa, tira uma fotografia "
                            "das zonas de brincadeira já existentes na tua casa, antes de criares o quer que seja."
                        ),
                    },
                    {
                        "dia": "Dia 2",
                        "tarefa": "Ouve o Áudio do projeto e faz o download e imprime o Guia.",
                    },
                    {
                        "dia": "Dia 3",
                        "tarefa": (
                            "Clarificar o teu 'porquê': Porque é que é importante Criar um Refúgio de Brincadeira "
                            "independente! Quando a rotina diária nos consome, é muito fácil olhar para a organização "
                            "dos espaços de brincar como mais uma tarefa exaustiva na nossa imensa lista de afazeres. "
                            "'Para que serve ter o trabalho de montar zonas específicas, se os miúdos vão desarrumar "
                            "tudo dali a cinco minutos?'"
                        ),
                    },
                    {
                        "dia": "Dia 4",
                        "tarefa": (
                            "Dá a ti mesma permissão radical para deitar fora crenças antigas sobre como a casa "
                            "'deve' ser e usa o processo para criar o teu próprio refúgio. Identifica-as usando o Guia."
                        ),
                    },
                    {
                        "dia": "Dias 5, 6 e 7",
                        "tarefa": (
                            "Observa o Brincar dos teus filhos 3 Vezes — repara em três momentos em que "
                            "brinquem de forma autónoma (a explorar, absorvidos em algo, por escolha própria)."
                        ),
                        "detalhes": (
                            "Repara no que já tens, ou seja, Observa o Brincar dos teus filhos 3 Vezes. "
                            "Os miúdos já brincam sozinhos mais do que imaginas, mas nem sempre reconhecemos a brincadeira "
                            "(às vezes parece que estão só a vaguear, a fazer tolice ou a criar confusão).\n\n"
                            "- **Bloco de Notas Rápido no Telemóvel:** cria uma nota fixa com o nome 'Momentos de Brincadeira' "
                            "e, sempre que apanhares os miúdos absorvidos em algo sozinhos (mesmo que seja a alinhar "
                            "carrinhos ou a olhar fixamente para as formigas no chão), escreve apenas uma linha rápida: "
                            "`10:15 - A construir uma torre com caixas de sapatos; 14:30 - A inventar uma história com os bonecos.`\n"
                            "- **O 'Bloco de Notas de Bolso' de Papel:** deixa um pequeno bloco de notas e uma caneta em cima "
                            "da bancada da cozinha ou na mesa de centro. A ideia é ser físico e imediato: passas, vês, "
                            "rabiscas duas palavras e segues com a tua vida.\n"
                            "- **O Registo Fotográfico Silencioso:** se não tens pachorras para escrever apontamentos, usa a "
                            "câmara do telemóvel. Tira uma fotografia rápida e discreta (sem flash) de três momentos "
                            "diferentes em que eles estejam a brincar de forma autónoma. No final do dia, tens o registo "
                            "visual perfeito na tua galeria.\n"
                            "- **O 'Check-in' Mental ao Fim do Dia:** se fores daquelas pessoas que prefere não carregar tralha "
                            "atrás, usa os momentos de transição (por exemplo, quando te deitas à noite ou enquanto bebes o teu "
                            "chá) para recordar o dia e apontar mentalmente ou num papel: *'Hoje vi o João a inventar um jogo "
                            "com almofadas e a Maria a desenhar sozinha durante 10 minutos.'*\n"
                            "- **Partilha connosco** as fotos do Antes + Depois e/ou da observação que fizeste dos 3 momentos "
                            "de brincadeira autónoma!"
                        ),
                    },
                ],
            },
            {
                "semana": "Semana 2 · Remover (sugestão: de 22 a 28 novembro)",
                "resumo_semana": "Vamos começar a preparar o terreno, abrindo espaço físico e mental em casa.",
                "dias": [
                    {
                        "dia": "Dias 1 a 7",
                        "tarefa": (
                            "Retira, destralha e elimina três brinquedos, por dia ou ao longo da semana: "
                            "a) brinquedos ou peças partidas; b) com peças em falta; c) que geram ruído visual; "
                            "d) que brincam pela criança (automáticos, em que a criança só observa ou só ouve). "
                            "Coloca esses itens no lixo, na reciclagem ou doa-os, criando espaço em branco. "
                            "Tira uma fotografia dos três artigos que decidiste retirar e partilha. "
                            "Partilha connosco as fotos do Antes + Depois e/ou do que removeste!"
                        ),
                    },
                ],
            },
            {
                "semana": "Semana 3 · Remover (sugestão: de 29 de novembro a 5 de dezembro)",
                "resumo_semana": "Rotação e Limpeza de Superfícies: Vamos dar uma nova perspetiva ao que já tens e limpar o campo de ação.",
                "dias": [
                    {
                        "dia": "Dias 1 a 3",
                        "tarefa": (
                            "Escolhe três brinquedos ou categorias de brinquedos (como um conjunto de Lego ou um saco de bonecas) "
                            "e guarda-os num armário fora de vista por um tempo."
                        ),
                    },
                    {
                        "dia": "Dias 4 a 7",
                        "tarefa": (
                            "Identifica três superfícies de brincadeira (como a mesa de centro, a mesa de jantar ou um tapete) "
                            "e limpa-as completamente, removendo tudo para prepará-las para as futuras zonas. "
                            "Partilha connosco as fotos do Antes + Depois e/ou dos brinquedos que guardaste ou mesmo das "
                            "superfícies que desimpediste!!"
                        ),
                    },
                ],
            },
            {
                "semana": "Semana 4 · Inspiração (sugestão: de 6 de dezembro a 12 de dezembro)",
                "resumo_semana": "Aprende a dar o primeiro impulso sem assumires o papel de animador de serviço constante.",
                "dias": [
                    {
                        "dia": "Dia 1",
                        "tarefa": (
                            "Modelar: Experimenta modelar a brincadeira de forma discreta (por exemplo, pegar numa boneca e dar-lhe boa noite ou juntar blocos) "
                            "para acender a faísca e deixar que a criança assuma o comando.\n"
                            "• Repara em como reage quando te afastas — se pedir colo ou atenção, volta mais cedo, faz uma breve conexão calma e recomeça sem drama nem julgamentos."
                        ),
                    },
                    {
                        "dia": "Dia 2",
                        "tarefa": (
                            "Repetir o impulso com leveza: volta a modelar de forma discreta noutra altura do dia, evitando assumir o papel de animadora ou de quem dirige o jogo.\n"
                            "• Repara em como reage quando te afastas — se pedir colo ou atenção, volta mais cedo, faz uma breve conexão calma e recomeça sem drama nem julgamentos."
                        ),
                    },
                    {
                        "dia": "Dia 3",
                        "tarefa": (
                            "Os primeiros 30 segundos do 'já venho': quando a vires já absorvida a brincar, avisa com naturalidade que vais tratar de algo rápido "
                            "(como pousar um copo ou carregar a máquina) e diz 'já venho', regressando ao fim de cerca de 30 segundos.\n"
                            "• Repara em como reage quando te afastas — se pedir colo ou atenção, volta mais cedo, faz uma breve conexão calma e recomeça sem drama nem julgamentos."
                        ),
                    },
                    {
                        "dia": "Dia 4",
                        "tarefa": (
                            "Aumentar ligeiramente o tempo: repete a técnica do 'já venho' num ou dois momentos do dia, alargando a ausência para cerca de 1 a 2 minutos, "
                            "sempre com regresso previsível e tranquilo.\n"
                            "• Repara em como reage quando te afastas — se pedir colo ou atenção, volta mais cedo, faz uma breve conexão calma e recomeça sem drama nem julgamentos."
                        ),
                    },
                    {
                        "dia": "Dias 5, 6 e 7",
                        "tarefa": (
                            "Caçar os 3 minutos: sempre que notares que entrou numa brincadeira contínua, ativa o modo 'pés de lã': fala em voz baixa, coloca o telemóvel em silêncio, "
                            "não interrompas e cronometra discretamente até aos 3 minutos.\n"
                            "• Partilha connosco as fotos do Antes + Depois e/ou da observação que fizeste dos 3 momentos de brincadeira autónoma! E celebra, partilhando connosco estas novas conquistas."
                        ),
                    },
                ],
            },
            {
                "semana": "Semana 5 · Zonas: Imaginação e Confusão (sugestão: de 13 de dezembro a 19 de dezembro)",
                "resumo_semana": "Começamos a estruturar oficialmente as primeiras zonas físicas de autonomia.\nO Desafio Prático.",
                "dias": [
                    {
                        "dia": "Dia 1",
                        "tarefa": (
                            "Escolher o sítio e a superfície da Zona da Imaginação: escolhe uma das superfícies que limpaste na semana 3 "
                            "(ou um canto com boa luz natural e perto de ti, como a sala ou a cozinha) e prepara um tabuleiro móvel "
                            "ou usa a própria mesa de centro para que a criança possa construir e guardar criações a meio."
                        ),
                    },
                    {
                        "dia": "Dia 2",
                        "tarefa": (
                            "Reunir e curar os materiais da Zona da Imaginação: junta elementos de faz de conta simples e abertos, "
                            "como blocos, carrinhos, bonecos, figuras, fantoches ou roupas de disfarce (evitando peças pequenas se houver um bebé por perto), "
                            "colocando-os num cesto ou caixa baixa acessível."
                        ),
                    },
                    {
                        "dia": "Dia 3",
                        "tarefa": (
                            "Estrear a Zona da Imaginação: deixa o espaço pronto e convida a brincadeira de forma leve, "
                            "permitindo que a criança decida o cenário, as personagens e a história sem interrupções."
                        ),
                    },
                    {
                        "dia": "Dia 4",
                        "tarefa": (
                            "Escolher o local mais prático para a Zona da Confusão (pop-up): escolhe um sítio onde possas limpar sem stress "
                            "(longe de alcatifas ou sofás difíceis), como a cozinha, a mesa de jantar, a varanda ou a banheira, "
                            "e prepara uma base protetora (tabuleiro, cavalete ou folha de plástico)."
                        ),
                    },
                    {
                        "dia": "Dia 5",
                        "tarefa": (
                            "Reunir os materiais sensoriais e combinar limites: separa um material tátil — como espuma de barbear, "
                            "tintas laváveis, arroz, feijão, massa, plasticina ou areia cinética — e define uma regra simples e clara antes de começar "
                            "(por exemplo, que tudo fica dentro do tabuleiro ou da banheira)."
                        ),
                    },
                    {
                        "dia": "Dia 6",
                        "tarefa": (
                            "Montar e explorar a Zona da Confusão: apresenta a proposta sensorial num formato pop-up "
                            "(como uma 'lavagem de carros' com água e esponjas no pátio, pintura na mesa ou exploração na banheira) "
                            "e observa como a criança explora texturas e movimentos com o corpo."
                        ),
                    },
                    {
                        "dia": "Dia 7",
                        "tarefa": (
                            "Encerrar, limpar e ajustar: faz a arrumação em conjunto ou de forma tranquila, repara no que funcionou melhor "
                            "para a tua paciência e para a autonomia da criança, e tira uma fotografia para registar o progresso antes de avançar.\n"
                            "• Partilha connosco as fotos do Antes + Depois e/ou da observação que fizeste das 2 zonas ou de apenas uma delas! "
                            "E celebra, partilhando connosco estas novas conquistas."
                        ),
                    },
                ],
            },
            {
                "semana": "Semana 6 · Zonas: A Zona do Movimento e a Zona do Silêncio (sugestão: de 20 de dezembro a 26 de dezembro)",
                "resumo_semana": "Começamos a estruturar A Zona do Movimento e a Zona do Silêncio.\nO Desafio Prático.",
                "dias": [
                    {
                        "dia": "Dia 1",
                        "tarefa": (
                            "Avaliar o espaço e a segurança da Zona do Movimento: escolhe um canto livre de quinas afiadas, vidro ou mesas de centro pesadas "
                            "(como a sala, um quarto ou uma cave) e define o limite do que é permitido saltar ou trepar."
                        ),
                    },
                    {
                        "dia": "Dia 2",
                        "tarefa": (
                            "Reunir os materiais fáceis de movimento: junta tapete ou colchonete, almofadas do sofá, colchões extra, mantas e blocos de ioga "
                            "para criares uma base macia e segura."
                        ),
                    },
                    {
                        "dia": "Dia 3",
                        "tarefa": (
                            "Estrear e dinamizar a Zona do Movimento: monta o espaço, liga uma música animada e mostra na prática que ali é seguro rolar, "
                            "dar cambalhotas e descarregar energia no fim do dia ou em dias de chuva."
                        ),
                    },
                    {
                        "dia": "Dia 4",
                        "tarefa": (
                            "Escolher o refúgio da Zona do Silêncio: identifica um canto calmo, um recanto no quarto ou a própria cama da criança, "
                            "e prepara uma estrutura simples (uma toalha de mesa sobre cadeiras, tenda ou dossel)."
                        ),
                    },
                    {
                        "dia": "Dia 5",
                        "tarefa": (
                            "Compor o conforto e a iluminação: coloca um pufe ou cadeira confortável, cobertores, bonecos, objetos de apego e um cesto de livros; "
                            "se fizer sentido, junta luzes suaves (como luzes de fada ou um candeeiro de sal)."
                        ),
                    },
                    {
                        "dia": "Dia 6",
                        "tarefa": (
                            "Criar o ritual de conexão na Zona do Silêncio: faz um momento curto de leitura, colo ou time-in para acalmar após uma birra, "
                            "mostrando que o espaço serve tanto para ligação convosco como para autorregulação a sós."
                        ),
                    },
                    {
                        "dia": "Dia 7",
                        "tarefa": (
                            "Observar e ajustar o equilíbrio: repara se a energia do dia acalmou mais depressa e tira uma foto das duas zonas para registar o progresso. "
                            "E celebra, partilhando connosco estas novas conquistas."
                        ),
                    },
                ],
            },
            {
                "semana": "Semana 7 · Zonas: A Zona de Foco e os Primeiros 30 Minutos de Autonomia (sugestão: de 27 de dezembro a 2 de janeiro)",
                "resumo_semana": "Começamos a estruturar A Zona de Foco.\nO Desafio Prático.",
                "dias": [
                    {
                        "dia": "Dia 1",
                        "tarefa": (
                            "Escolher a localização da Zona de Foco: reserva um canto afastado do reboliço principal da casa — onde possam fechar uma porta, "
                            "ficar virados para a parede ou usar auscultadores — com uma mesa e cadeira adaptadas (ou o chão para os mais novos)."
                        ),
                    },
                    {
                        "dia": "Dia 2",
                        "tarefa": (
                            "Simplificar a superfície e o armazenamento: deixa a secretária o mais minimalista possível e separa os materiais com intenção "
                            "(puzzles, manipulativos, kits de ciência, trabalhos de casa, livros escolares ou tecnologia com supervisão)."
                        ),
                    },
                    {
                        "dia": "Dia 3",
                        "tarefa": (
                            "Definir a regra da \"tarefa de cada vez\": combina que se tira um item de cada vez (um puzzle, uma experiência ou um tablet), "
                            "termina-se ou pousa-se no lugar antes de abrir o seguinte, para não virar caos."
                        ),
                    },
                    {
                        "dia": "Dia 4",
                        "tarefa": (
                            "Preparar o primeiro convite de foco: deixa um puzzle com algumas peças já encaixadas ou um kit simples pronto na mesa "
                            "para reduzir a fricção de arranque."
                        ),
                    },
                    {
                        "dia": "Dia 5",
                        "tarefa": (
                            "Testar uma sessão curta de atenção: acompanha o início se for necessário (sobretudo em atividades delicadas ou com ecrãs) "
                            "e depois recua discretamente para fomentar a autonomia."
                        ),
                    },
                    {
                        "dia": "Dia 6",
                        "tarefa": (
                            "Caçar os 30 minutos de brincadeira independente: soma os blocos de brincadeira autónoma ao longo do dia nas várias zonas "
                            "(movimento, imaginação, confusão, silêncio e foco) e aproveita para beber café, ler ou responder a mensagens sem interromper."
                        ),
                    },
                    {
                        "dia": "Dia 7",
                        "tarefa": (
                            "Rever o que pede apoio e o que já funciona: nota que materiais exigem mais supervisão e tira uma fotografia da Zona de Foco "
                            "para acompanhar a evolução. E celebra, partilhando connosco estas novas conquistas."
                        ),
                    },
                ],
            },
            {
                "semana": "Semana 8 · Convites de Brincadeira (Utensílios de Cozinha e Confusão) (sugestão: de 3 de dezembro a 8 de janeiro)",
                "resumo_semana": "Nesta semana, começamos a convidar à Brincadeira independente.",
                "dias": [
                    {
                        "dia": "Dia 1",
                        "tarefa": (
                            "Preparar um strew de cozinha inesperado: escolhe dois ou três utensílios seguros (caixas Tupperware, espremedor de limões, "
                            "colheres de medição, copos de empilhar) e coloca-os num local fora do habitual sem instruções."
                        ),
                    },
                    {
                        "dia": "Dias 2 e 3",
                        "tarefa": (
                            "Observar sem intervir: deixa a criança descobrir funções novas para os objetos quotidianos e anota mentalmente "
                            "o que despertou mais curiosidade."
                        ),
                    },
                    {
                        "dia": "Dias 4 e 5",
                        "tarefa": (
                            "Planear um convite da zona de Confusão na base protetora: escolhe um material novo ou pouco frequente "
                            "(arroz, feijão, massa seca, areia cinética, plasticina, argila ou espuma de barbear) e monta-o no tabuleiro ou na zona pop-up. "
                            "Combinar textura e ferramentas: junta colheres, espátulas, funis ou copos ao material sensorial e relembra o limite físico da bandeja ou da mesa antes de começar."
                        ),
                    },
                    {
                        "dia": "Dia 6",
                        "tarefa": (
                            "Registar e celebrar a exploração: tira uma foto ou vídeo curto do processo (não apenas do resultado final) para fixar o que resultou melhor."
                        ),
                    },
                    {
                        "dia": "Dia 7",
                        "tarefa": (
                            "Limpeza consciente e balanço: faz a limpeza com calma, descarta ou guarda o material sensorial em segurança e toma nota de qual convite "
                            "segurou a atenção por mais tempo. E celebra, partilhando connosco estas novas conquistas."
                        ),
                    },
                ],
            },
            {
                "semana": "Semana 9 · Convites com Elementos da Natureza, Movimento, Foco e Silêncio (sugestão: de 9 de dezembro a 15 de janeiro)",
                "resumo_semana": "Alterna convites simples em cada uma das zonas sem sobrecarregar o espaço.",
                "dias": [
                    {
                        "dia": "Dia 1",
                        "tarefa": (
                            "Recolha: apanha folhas, flores caídas, pedras, bolotas ou um pouco de terra num recipiente "
                            "(verificando sempre a segurança para a idade) e dispõe-nos acessíveis para exploração livre."
                        ),
                    },
                    {
                        "dia": "Dia 2",
                        "tarefa": (
                            "Convite aos Movimentos: reorganiza almofadas, mantas ou colchões numa mini pista de obstáculos "
                            "ou numa nova configuração e junta música para convidar ao salto e ao equilíbrio."
                        ),
                    },
                    {
                        "dia": "Dia 3",
                        "tarefa": (
                            "Convite ao Foco: deixa um puzzle semi-montado, um desafio de lógica ou um kit científico aberto "
                            "na mesa de trabalho, pronto a iniciar sem precisar de montagem prévia."
                        ),
                    },
                    {
                        "dia": "Dia 4",
                        "tarefa": (
                            "Convite ao Silêncio: pousa um livro novo ou diferente aberto sobre uma manta fofa, "
                            "com um boneco de apego ao lado e luz suave, para convidar à leitura e à pausa."
                        ),
                    },
                    {
                        "dia": "Dia 5",
                        "tarefa": (
                            "Alternar convites sem sobrecarregar: não coloques os quatro convites todos ao mesmo tempo; "
                            "escolhe um ou dois conforme a energia do dia (agitação vs. cansaço)."
                        ),
                    },
                    {
                        "dia": "Dia 6",
                        "tarefa": (
                            "Aplicar o \"já venho\" sobre os convites: quando a criança engatar num dos convites, "
                            "usa ausências curtas e previsíveis para consolidar a confiança na brincadeira a sós."
                        ),
                    },
                    {
                        "dia": "Dia 7",
                        "tarefa": (
                            "Mapear o \"menu\" da família: anota os dois convites que mais resultaram para reutilizares "
                            "em dias difíceis sem teres de inventar do zero. Partilha as conquistas!"
                        ),
                    },
                ],
            },
            {
                "semana": "Semana 10 · Combinação de Tarefas (sugestão: de 16 de dezembro a 22 de janeiro)",
                "resumo_semana": "Reduz o atrito das tarefas domésticas combinando-as com estímulos agradáveis ou presença leve.",
                "dias": [
                    {
                        "dia": "Dia 1",
                        "tarefa": (
                            "Identificar um desafio de tarefas diário: escolhe uma obrigação que te pesa (loiça, roupa, jantar ou e-mails) "
                            "e define o que queres juntar-lhe (música, podcast ou um convite simples para a criança)."
                        ),
                    },
                    {
                        "dia": "Dia 2",
                        "tarefa": (
                            "Testar a combinação de tarefas domésticas para ti: junta uma tarefa prática a um estímulo agradável "
                            "(como ouvir um podcast enquanto lavas a loiça ou estendes roupa) para reduzir o atrito."
                        ),
                    },
                    {
                        "dia": "Dia 3",
                        "tarefa": (
                            "Testar a combinação de tarefas na cozinha: prepara o jantar ao mesmo tempo que montas um convite sensorial "
                            "ou de cozinha na bancada/mesa ao lado, mantendo a tua própria tarefa."
                        ),
                    },
                    {
                        "dia": "Dia 4",
                        "tarefa": (
                            "Combinar presença leve e tarefa: dobra roupa ou arruma a despensa enquanto a criança brinca perto, "
                            "respondendo com brevidade para não quebrar o fluxo dela."
                        ),
                    },
                    {
                        "dia": "Dia 5",
                        "tarefa": (
                            "Ajustar o nível de ruído e exigência: se a combinação de tarefas te deixar dispersa, "
                            "reduz a complexidade da tarefa doméstica em vez de desistires do método."
                        ),
                    },
                    {
                        "dia": "Dia 6",
                        "tarefa": (
                            "Partilhar duas combinações vencedoras: escolhe e regista (ou partilha com alguém de confiança/comunidade) "
                            "duas duplas de tarefas que funcionaram mesmo na tua rotina."
                        ),
                    },
                    {
                        "dia": "Dia 7",
                        "tarefa": (
                            "Consolidar o hábito: escolhe uma combinação fixa para os dias de semana mais corridos. "
                            "Partilha as conquistas!"
                        ),
                    },
                ],
            },
            {
                "semana": "Semana 11 · O Efeito Dia de Natal e as 3 Horas de Brincadeira Independente (sugestão: de 23 de dezembro a 31 de janeiro)",
                "resumo_semana": "Reativa a rotação, orquestra o sistema completo e celebra a transformação do teu refúgio.",
                "dias": [
                    {
                        "dia": "Dia 1",
                        "tarefa": (
                            "Reabrir o armário da rotação: escolhe um dos conjuntos guardados na Semana 3 (ou começa por apenas um item) "
                            "para testar o efeito novidade sem gastar dinheiro."
                        ),
                    },
                    {
                        "dia": "Dia 2",
                        "tarefa": (
                            "Observar a reação inicial: deixa o brinquedo reaparecer num espaço limpo e repara se gera um pico "
                            "de entusiasmo e jogo mais longo."
                        ),
                    },
                    {
                        "dia": "Dia 3",
                        "tarefa": (
                            "Reintroduzir os restantes itens em doses: vai devolvendo o resto da rotação ao longo da semana "
                            "em vez de despejares tudo de uma vez, preservando o espaço em branco."
                        ),
                    },
                    {
                        "dia": "Dia 4",
                        "tarefa": (
                            "Orquestrar o dia com o sistema completo: combina zonas preparadas, convites pontuais, rotação "
                            "e saídas curtas com o \"já venho\" logo desde a manhã."
                        ),
                    },
                    {
                        "dia": "Dia 5",
                        "tarefa": (
                            "Contabilizar os blocos de autonomia: regista os períodos de brincadeira independente ao longo do dia "
                            "(sem precisarem de ser seguidos) até somares o marco das 3 horas."
                        ),
                    },
                    {
                        "dia": "Dia 6, 7, 8 e 9",
                        "tarefa": (
                            "Manter a manutenção leve: faz apenas uma reposição rápida das superfícies e retira peças partidas "
                            "ou materiais esgotados para o refúgio continuar sustentável. Repete ou roda brinquedos, ou roda por zonas, as vezes que necessárias, com convite e combinações com as tuas tarefas. Delicia-te com os silêncios da brincadeira independente!"
                        ),
                    },
                    {
                        "dia": "Dia 10",
                        "tarefa": (
                            "Celebrar o \"Antes e Depois\" e planear a próxima iteração: compara as fotos iniciais com o estado atual, "
                            "celebra o teu papel de designer da casa e decide que zona ou material merece evoluir para o próximo nível "
                            "à medida que a criança cresce. Partilha todas as novas conquistas!"
                        ),
                    },
                ],
            },
        ],
    },
    "COMO É QUE O TEMPO NOS SERVE": {
        "meses": "Meses 4 a 6 · Ritmos, Rituais e Capacidade",
        "abre_em": date(2027, 2, 1),
        "fecha_em": ultimo_dia_do_mes(2027, 4),
        "proposta": "Desenhar um ritmo semanal leve e 2 rituais de transição (manhã e fim de dia) ajustados à capacidade real da família.",
        "video_url": "",
        "audio_url": "",
        "pdf_url": "",
        "semanas": [
            {
                "semana": "Semana 1 · Mapear Ritmos e Transições",
                "resumo_semana": "Observar onde há mais pressa ou desgaste ao longo da semana.",
                "dias": [
                    {"dia": "Dia 1", "tarefa": "Anotar os momentos de maior pressa na rotina da manhã."},
                    {"dia": "Dia 2", "tarefa": "Anotar os momentos de maior tensão no fim do dia."},
                    {"dia": "Dia 3", "tarefa": "Identificar o que pode ser simplificado sem perder o essencial."},
                    {"dia": "Dias 4 a 7", "tarefa": "Testar pequenas pausas de transição."},
                ],
            },
            {
                "semana": "Semana 2 · Rituais de Ancoragem",
                "resumo_semana": "Criar rituais simples e previsíveis para a família.",
                "dias": [
                    {"dia": "Dia 1", "tarefa": "Escolher um ritual curto para a manhã."},
                    {"dia": "Dia 2", "tarefa": "Escolher um ritual curto para o fim da tarde/deitar."},
                    {"dia": "Dia 3", "tarefa": "Explicar os rituais às crianças de forma simples."},
                    {"dia": "Dias 4 a 7", "tarefa": "Praticar e ajustar à capacidade real da família."},
                ],
            },
        ],
    },
    "COMO É QUE A ENERGIA NOS SERVE": {
        "meses": "Meses 7 a 9 · Laços, Descanso e Criatividade",
        "abre_em": date(2027, 5, 1),
        "fecha_em": ultimo_dia_do_mes(2027, 7),
        "proposta": "Construir um plano de reposição energética onde descanso, vínculos e brincadeira criativa tenham lugar protegido.",
        "video_url": "",
        "audio_url": "",
        "pdf_url": "",
        "semanas": [
            {
                "semana": "Semana 1 · Radar de Energia",
                "resumo_semana": "Reconhecer o que recarrega e o que esgota cada membro da família.",
                "dias": [
                    {"dia": "Dia 1", "tarefa": "Listar 3 coisas que recarregam a tua energia."},
                    {"dia": "Dia 2", "tarefa": "Listar 3 coisas que drenam a tua energia."},
                    {"dia": "Dia 3", "tarefa": "Observar o nível de energia das crianças ao longo do dia."},
                    {"dia": "Dias 4 a 7", "tarefa": "Ajustar o ritmo diário aos picos de energia."},
                ],
            },
            {
                "semana": "Semana 2 · Descanso e Criatividade",
                "resumo_semana": "Reservar tempo protegido para descanso real e criação.",
                "dias": [
                    {"dia": "Dia 1", "tarefa": "Marcar um bloco curto de descanso sem ecrãs."},
                    {"dia": "Dia 2", "tarefa": "Propor um convite criativo simples em família."},
                    {"dia": "Dia 3", "tarefa": "Cuidar de um momento de ligação tranquila a dois ou em grupo."},
                    {"dia": "Dias 4 a 7", "tarefa": "Avaliar como a família se sente com estas pausas."},
                ],
            },
        ],
    },
    "COMO É QUE EVOLUÍMOS JUNTOS": {
        "meses": "Meses 10 a 12 · Resiliência, Carácter e Legado",
        "abre_em": date(2027, 8, 1),
        "fecha_em": ultimo_dia_do_mes(2027, 10),
        "proposta": "Consolidar o percurso anual num registo de memória familiar (caderno, linha do tempo ou carta) que celebre o crescimento conjunto.",
        "video_url": "",
        "audio_url": "",
        "pdf_url": "",
        "semanas": [
            {
                "semana": "Semana 1 · Memória do Ano",
                "resumo_semana": "Rever os passos dados ao longo dos meses.",
                "dias": [
                    {"dia": "Dia 1", "tarefa": "Rever os temas mensais e escolher 3 momentos marcantes."},
                    {"dia": "Dia 2", "tarefa": "Conversar em família sobre o que superaram juntos."},
                    {"dia": "Dia 3", "tarefa": "Reunir fotos, desenhos ou notas do percurso."},
                    {"dia": "Dias 4 a 7", "tarefa": "Começar o registo de memória familiar."},
                ],
            },
            {
                "semana": "Semana 2 · Carta e Intenção de Legado",
                "resumo_semana": "Escrever o que fica como semente para o futuro.",
                "dias": [
                    {"dia": "Dia 1", "tarefa": "Escrever uma mensagem ou carta para a família."},
                    {"dia": "Dia 2", "tarefa": "Identificar valores que querem cultivar no próximo ciclo."},
                    {"dia": "Dia 3", "tarefa": "Partilhar o registo num momento sereno."},
                    {"dia": "Dias 4 a 7", "tarefa": "Guardar o registo e celebrar o caminho."},
                ],
            },
        ],
    },
}

# --- 6. SESSÕES AO VIVO / BIBLIOTECA DE MENTORIA ---
SESSOES_MENTORIA = [
    {
        "titulo": "Como funciona o Safe Q",
        "data": "Novembro 2026",
        "tema": "Sessões ao Vivo e o Questionário Safe Q",
        "video_url": "https://youtu.be/PfMjnBmuN_w",
        "resumo": "Como funionam as sessão ao vivo orientadas pelo Safe Q.",
        "marcas": [],
    },
    {
        "titulo": "Sessão de Boas Vindas",
        "data": "Outubro 2026",
        "tema": "Espaço",
        "video_url": "https://drive.google.com/file/d/1XTjAwHFhuucwQaNfsyccBEs0_eaQYnXs/view?usp=drive_link",
        "resumo": "Bem Vindas ao NINHO 2026.",
        "marcas": [],
    },
    {
        "titulo": "Sessão ao Vivo #02 - Lar",
        "data": "Novembro 2026",
        "tema": "Autoridade",
        "video_url": "https://drive.google.com/file/d/1dFi8xnfE10Xqo5LgSIhIR2tBgQL9a9qH/view?usp=drive_link",
        "resumo": "Como manter autoridade sem ser autoriária, Rotina dos Banhos.",
        "marcas": [
            "06:00 — teste 1 - Brincadeira independente",
            "22:50 — teste2 - ",
            "41:30 — teste 3 -",
        ],
    },
    {
        "titulo": "Sessão ao Vivo #01 - Envolvente",
        "data": "9 de dezembro de 2026",
        "tema": "Tolerância às emoções 'negativas'",
        "video_url": "https://drive.google.com/file/d/1Qqbf1jRnNt9AZ4dgpx-WHH3xSGndYBIW/view?usp=drive_link",
        "resumo": "Nova App Ninho, aborrecimento e ecrãs, tolerância às emoções 'negativas', álbuns de fotografias, diferença entre recordar e ficar preso no passado.",
        "marcas": [],
    },
    {
        "titulo": "Sessão ao Vivo #02 - Envolvente",
        "data": "30 de dezembro de 2026",
        "tema": "Pensamentos atomáticos, ou Pensamentos úteis alinhados com valores'",
        "video_url": "https://drive.google.com/file/d/190DXo8cDiOMv6Rs7JuD1MQdzqyOSyhZQ/view?usp=drive_link",
        "resumo": "Acontecimneto -> Gatilho -> Pensamento automático -> Reação vs Acontecimneto -> Gatilho -> Pensamento automático -> PAUSA & Expressão de escape  + Redireção -> novo Pensamento util e alinhado com valores -> nova Emoção ->  >Redireção para a Aprendizagem.",
        "marcas": [],
    },
]

# --- 7. CABEÇALHO ---
col_h1, col_h2 = st.columns([5, 1])
with col_h1:
    st.markdown(
        """
        <div class="ninho-header" style="text-align:left; padding-bottom:0.25rem;">
            <div class="ninho-sub">Programa · Remédio de Família</div>
            <div class="ninho-title" style="font-size:2.1rem;">NINHO</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with col_h2:
    st.write("")
    if st.button("Sair", use_container_width=True):
        st.session_state.autenticado = False
        st.rerun()

# --- 8. MANDALA SVG COM TEXTOS CURVOS NOS 4 ARCOS E NOS 12 MESES ---
svg_mandala = """
<div style="display:flex; justify-content:center; align-items:center; width:100%;">
  <svg viewBox="-375 -375 750 750" width="100%" style="max-width:560px; height:auto; font-family:Georgia, serif;">
    <defs>
      <radialGradient id="troncoGrad" cx="50%" cy="50%" r="50%">
        <stop offset="0%" stop-color="#D9BA92"/>
        <stop offset="55%" stop-color="#C8A274"/>
        <stop offset="88%" stop-color="#B18758"/>
        <stop offset="100%" stop-color="#7B5938"/>
      </radialGradient>

      <path id="arcoEspaco" d="M 30 -316.6 A 318 318 0 0 1 316.6 30" fill="none"/>
      <path id="arcoTempo" d="M 316.6 30 A 318 318 0 0 1 30 316.6" fill="none"/>
      <path id="arcoEnergia" d="M -30 316.6 A 318 318 0 0 1 -316.6 30" fill="none"/>
      <path id="arcoEvolucao" d="M -316.6 -30 A 318 318 0 0 1 -30 -316.6" fill="none"/>

      <path id="mesArc0" d="M 7.5 -242.9 A 243 243 0 0 1 118.2 -212.3" fill="none"/>
      <path id="mesArc1" d="M 124.8 -208.5 A 243 243 0 0 1 208.5 -124.8" fill="none"/>
      <path id="mesArc2" d="M 212.3 -118.2 A 243 243 0 0 1 242.9 -7.5" fill="none"/>

      <path id="mesArc3" d="M 242.9 7.5 A 243 243 0 0 1 212.3 118.2" fill="none"/>
      <path id="mesArc4" d="M 208.5 124.8 A 243 243 0 0 1 124.8 208.5" fill="none"/>
      <path id="mesArc5" d="M 118.2 212.3 A 243 243 0 0 1 7.5 242.9" fill="none"/>

      <path id="mesArc6" d="M -7.5 242.9 A 243 243 0 0 1 -118.2 212.3" fill="none"/>
      <path id="mesArc7" d="M -124.8 208.5 A 243 243 0 0 1 -208.5 124.8" fill="none"/>
      <path id="mesArc8" d="M -212.3 118.2 A 243 243 0 0 1 -242.9 7.5" fill="none"/>

      <path id="mesArc9" d="M -242.9 -7.5 A 243 243 0 0 1 -212.3 -118.2" fill="none"/>
      <path id="mesArc10" d="M -208.5 -124.8 A 243 243 0 0 1 -124.8 -208.5" fill="none"/>
      <path id="mesArc11" d="M -118.2 -212.3 A 243 243 0 0 1 -7.5 -242.9" fill="none"/>
    </defs>

    <path d="M 0 -345 A 345 345 0 0 1 345 0 L 265 0 A 265 265 0 0 0 0 -265 Z" fill="#8FB0B5" opacity="0.88"/>
    <path d="M 345 0 A 345 345 0 0 1 0 345 L 0 265 A 265 265 0 0 0 265 0 Z" fill="#A9B5A8" opacity="0.88"/>
    <path d="M 0 345 A 345 345 0 0 1 -345 0 L -265 0 A 265 265 0 0 0 0 265 Z" fill="#D5B3AE" opacity="0.88"/>
    <path d="M -345 0 A 345 345 0 0 1 0 -345 L 0 -265 A 265 265 0 0 0 -265 0 Z" fill="#D4CFA9" opacity="0.88"/>

    <text font-size="13.5" font-weight="bold" letter-spacing="1.8" fill="#1F2D30">
      <textPath href="#arcoEspaco" startOffset="50%" text-anchor="middle">COMO É QUE O ESPAÇO NOS SERVE</textPath>
    </text>
    <text font-size="13.5" font-weight="bold" letter-spacing="1.8" fill="#232D23">
      <textPath href="#arcoTempo" startOffset="50%" text-anchor="middle">COMO É QUE O TEMPO NOS SERVE</textPath>
    </text>
    <text font-size="13.5" font-weight="bold" letter-spacing="1.8" fill="#3B2320">
      <textPath href="#arcoEnergia" startOffset="50%" text-anchor="middle">COMO É QUE A ENERGIA NOS SERVE</textPath>
    </text>
    <text font-size="13.5" font-weight="bold" letter-spacing="1.8" fill="#34301B">
      <textPath href="#arcoEvolucao" startOffset="50%" text-anchor="middle">COMO É QUE EVOLUÍMOS JUNTOS</textPath>
    </text>

    <circle cx="0" cy="0" r="265" fill="#F4F1EC" stroke="#5E564F" stroke-width="1.2"/>
    <circle cx="0" cy="0" r="222" fill="url(#troncoGrad)" stroke="#5E564F" stroke-width="1.5"/>

    <circle cx="0" cy="0" r="190" fill="none" stroke="#6E4E2E" stroke-width="0.9" opacity="0.55"/>
    <circle cx="0" cy="0" r="155" fill="none" stroke="#6E4E2E" stroke-width="1.1" opacity="0.5"/>
    <circle cx="0" cy="0" r="120" fill="none" stroke="#6E4E2E" stroke-width="0.8" opacity="0.55"/>
    <circle cx="0" cy="0" r="85" fill="none" stroke="#6E4E2E" stroke-width="1.0" opacity="0.5"/>
    <circle cx="0" cy="0" r="50" fill="none" stroke="#6E4E2E" stroke-width="0.9" opacity="0.6"/>
    <circle cx="0" cy="0" r="22" fill="#C9A374" stroke="#6E4E2E" stroke-width="1.2"/>

    <g stroke="#4A3826" stroke-width="1" opacity="0.75">
      <line x1="0" y1="-22" x2="0" y2="-265"/>
      <line x1="11" y1="-19" x2="132.5" y2="-229.5"/>
      <line x1="19" y1="-11" x2="229.5" y2="-132.5"/>
      <line x1="22" y1="0" x2="265" y2="0"/>
      <line x1="19" y1="11" x2="229.5" y2="132.5"/>
      <line x1="11" y1="19" x2="132.5" y2="229.5"/>
      <line x1="0" y1="22" x2="0" y2="265"/>
      <line x1="-11" y1="19" x2="-132.5" y2="229.5"/>
      <line x1="-19" y1="11" x2="-229.5" y2="132.5"/>
      <line x1="-22" y1="0" x2="-265" y2="0"/>
      <line x1="-19" y1="-11" x2="-229.5" y2="-132.5"/>
      <line x1="-11" y1="-19" x2="-132.5" y2="-229.5"/>
    </g>

    <g font-size="10.5" font-weight="bold" letter-spacing="1.2" fill="#2E2A27">
      <text><textPath href="#mesArc0" startOffset="50%" text-anchor="middle">LAR</textPath></text>
      <text><textPath href="#mesArc1" startOffset="50%" text-anchor="middle">ENVOLVENTE</textPath></text>
      <text><textPath href="#mesArc2" startOffset="50%" text-anchor="middle">PERTENÇA</textPath></text>

      <text><textPath href="#mesArc3" startOffset="50%" text-anchor="middle">RITMOS</textPath></text>
      <text><textPath href="#mesArc4" startOffset="50%" text-anchor="middle">RITUAIS</textPath></text>
      <text><textPath href="#mesArc5" startOffset="50%" text-anchor="middle">CAPACIDADE</textPath></text>

      <text><textPath href="#mesArc6" startOffset="50%" text-anchor="middle">LAÇOS</textPath></text>
      <text><textPath href="#mesArc7" startOffset="50%" text-anchor="middle">DESCANSO</textPath></text>
      <text><textPath href="#mesArc8" startOffset="50%" text-anchor="middle">CRIATIVIDADE</textPath></text>

      <text><textPath href="#mesArc9" startOffset="50%" text-anchor="middle">RESILIÊNCIA</textPath></text>
      <text><textPath href="#mesArc10" startOffset="50%" text-anchor="middle">CARÁCTER</textPath></text>
      <text><textPath href="#mesArc11" startOffset="50%" text-anchor="middle">LEGADO</textPath></text>
    </g>
  </svg>
</div>
"""

# --- 9. NAVEGAÇÃO PRINCIPAL (LANDING PAGE EM "NINHO - MENSAL") ---
aba_mandala, aba_boas_vindas, aba_projetos, aba_mentoria, aba_canteiro, aba_flor_nia, aba_info = st.tabs(
    [
        "🌳 Ninho - Mensal",
        "🎬 Bem Vindas",
        "🌱 Projetos Sazonais (4)",
        "🎥 Sessões ao Vivo - Biblioteca de Mentoria",
        "🌿 Canteiro",
        "𔓘 Flor NIA - Ninho em IA",
        "🪺 Sobre o Programa",
    ]
)

with aba_mandala:
    col_esq, col_dir = st.columns([1.15, 1])

    with col_esq:
        components.html(svg_mandala, height=565)

    with col_dir:
        opcoes_meses = [
            f"{m['num']}. {m['tema']} {'🟢' if data_ativa >= m['abre_em'] else '🔒'}"
            for m in MESES
        ]
        escolha = st.selectbox("Escolha o mês:", opcoes_meses, index=0)
        idx = opcoes_meses.index(escolha)
        dados_mes = MESES[idx]

        mes_aberto = data_ativa >= dados_mes["abre_em"]
        dias_restantes = (dados_mes["abre_em"] - data_ativa).days

        badge_html = (
            '<span class="badge-aberto">Aberto</span>'
            if mes_aberto
            else f'<span class="badge-bloqueado">Abre dia {dados_mes["abre_em"].strftime("%d/%m/%Y")}</span>'
        )

        st.markdown(
            f"""
            <div class="card-box">
                <div style="margin-bottom:0.4rem;">{badge_html}</div>
                <div style="font-size:0.78rem; letter-spacing:0.1em; color:#6B625A; text-transform:uppercase;">
                    Mês {dados_mes['num']} · {dados_mes['trimestre']}
                </div>
                <h3 style="margin:0.25rem 0 0.5rem 0; font-family:Georgia,serif;">{dados_mes['tema']}</h3>
                <p style="color:#4A433D; margin-bottom:0;">{dados_mes['resumo']}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if not mes_aberto:
            st.warning(
                f"Este conteúdo mensal abre no **dia 1** ({dados_mes['abre_em'].strftime('%d/%m/%Y')}). "
                f"Faltam **{dias_restantes}** dia(s)."
            )
        else:
            st.markdown("**🎧 Áudio / Conteúdo Temático Mensal**")
            if dados_mes.get("audio_url"):
                if "youtu" in dados_mes["audio_url"] or "vimeo" in dados_mes["audio_url"]:
                    st.video(dados_mes["audio_url"])
                else:
                    st.audio(link_stream_drive(dados_mes["audio_url"]))
                    st.link_button("Abrir no Google Drive", dados_mes["audio_url"])
            elif os.path.exists(dados_mes["audio"]):
                st.audio(dados_mes["audio"])
            else:
                st.info("Adicione o link em `audio_url` (ou um ficheiro <25MB em `conteudos/`).")

            st.markdown("**📄 Caderno PDF de Apoio**")
            if dados_mes.get("pdf_url"):
                st.link_button(
                    f"Abrir / Descarregar PDF · {dados_mes['tema']}",
                    dados_mes["pdf_url"],
                    use_container_width=True,
                )
            elif os.path.exists(dados_mes["pdf"]):
                with open(dados_mes["pdf"], "rb") as f_pdf:
                    st.download_button(
                        label=f"Descarregar PDF · {dados_mes['tema']}",
                        data=f_pdf.read(),
                        file_name=os.path.basename(dados_mes["pdf"]),
                        mime="application/pdf",
                        use_container_width=True,
                    )
            else:
                st.info("Adicione o link do PDF do Google Drive em `pdf_url` (ou um ficheiro <25MB em `conteudos/`).")

            if dados_mes.get("video"):
                st.markdown("**🎬 Vídeo de Apoio**")
                st.video(dados_mes["video"])

            # --- CAIXA DE COMENTÁRIOS POR CONTEÚDO MENSAL ---
            st.divider()
            st.markdown(f"**💬 Partilhas e Comentários · {dados_mes['tema']}**")
            mural = obter_mural_comentarios()
            mes_num = dados_mes["num"]

            with st.form(key=f"form_comentario_mes_{mes_num}", clear_on_submit=True):
                autor = st.text_input(
                    "O teu nome (ou família):",
                    placeholder="Ex: Ana",
                )
                texto_comentario = st.text_area(
                    "Deixa a tua reflexão, dúvida ou partilha sobre este mês:",
                    placeholder="O que ressoou contigo neste tema?",
                    height=90,
                )
                enviado = st.form_submit_button("Publicar comentário", use_container_width=True)
                if enviado:
                    if texto_comentario.strip():
                        mural[mes_num].append(
                            {
                                "autor": autor.strip() or "Família Ninho",
                                "data": datetime.now().strftime("%d/%m/%Y %H:%M"),
                                "texto": texto_comentario.strip(),
                            }
                        )
                        st.success("Comentário publicado neste mês!")
                        st.rerun()
                    else:
                        st.warning("Escreve uma mensagem antes de publicar.")

            comentarios_lista = mural.get(mes_num, [])
            if comentarios_lista:
                for item_c in reversed(comentarios_lista):
                    st.markdown(
                        f"""
                        <div class="comentario-box">
                            <div style="font-size:0.82rem; color:#6B625A; margin-bottom:0.2rem;">
                                <strong>{item_c['autor']}</strong> · {item_c['data']}
                            </div>
                            <div style="color:#2E2A27; white-space:pre-line;">{item_c['texto']}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
            else:
                st.caption("Ainda não há comentários neste mês. Sê a primeira a partilhar!")

with aba_boas_vindas:
    st.subheader("Bem Vindas ao NINHO")
    st.caption("Comece por aqui para conhecer o espaço e a dinâmica do programa.")
    cols_bv = st.columns(len(VIDEOS_BOAS_VINDAS))
    for idx_bv, bv in enumerate(VIDEOS_BOAS_VINDAS):
        with cols_bv[idx_bv]:
            with st.container(border=True):
                st.markdown(f"### {bv['titulo']}")
                st.write(bv["descricao"])
                if bv.get("video_url"):
                    st.video(bv["video_url"])
                else:
                    st.info("Cole o link do vídeo em `VIDEOS_BOAS_VINDAS`.")

with aba_projetos:
    st.subheader("Projetos Sazonais (Abrem no dia 1 e fecham no último dia do mês)")
    trimestre_sel = st.selectbox(
        "Selecione o eixo trimestral:",
        list(PROJETOS_SAZONAIS.keys()),
    )
    proj = PROJETOS_SAZONAIS[trimestre_sel]
    abre = proj["abre_em"]
    fecha = proj["fecha_em"]

    if data_ativa < abre:
        estado_proj = "por_abrir"
        badge_proj = f'<span class="badge-bloqueado">Abre em {abre.strftime("%d/%m/%Y")}</span>'
    elif data_ativa <= fecha:
        estado_proj = "aberto"
        badge_proj = f'<span class="badge-aberto">Aberto até {fecha.strftime("%d/%m/%Y")}</span>'
    else:
        estado_proj = "fechado"
        badge_proj = f'<span class="badge-fechado">Encerrado em {fecha.strftime("%d/%m/%Y")}</span>'

    proposta_formatada = proj["proposta"].replace("\n\n", "<br><br>").replace("\n", "<br>")

    st.markdown(
        f"""
        <div class="card-box">
            <div style="margin-bottom:0.4rem;">{badge_proj}</div>
            <div style="font-size:0.8rem; color:#6B625A;">{proj['meses']}</div>
            <h3 style="margin:0.2rem 0 0.5rem 0; font-family:Georgia,serif;">{trimestre_sel}</h3>
            <p style="font-size:1.02rem; line-height:1.55;">{proposta_formatada}</p>
            <div style="font-size:0.85rem; color:#5E564F; margin-top:0.75rem;">
                <strong>Janela do projeto:</strong> {abre.strftime("%d/%m/%Y")} a {fecha.strftime("%d/%m/%Y")} (último dia do mês)
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if estado_proj == "por_abrir":
        st.info(
            f"Este projeto sazonal abrirá no dia **{abre.strftime('%d/%m/%Y')}** e encerrará no último dia do mês (**{fecha.strftime('%d/%m/%Y')}**)."
        )
    elif estado_proj == "fechado":
        st.warning(
            f"A janela deste projeto sazonal fechou no último dia do mês (**{fecha.strftime('%d/%m/%Y')}**)."
        )
    else:
        if proj.get("video_url"):
            st.markdown("**🎬 Vídeo de Introdução ao Projeto**")
            st.video(proj["video_url"])

        col_media, col_pdf = st.columns([1.3, 1])

        with col_media:
            st.markdown("**🎧 Áudio do Projeto Trimestral**")
            if proj.get("audio_url"):
                if "youtu" in proj["audio_url"] or "vimeo" in proj["audio_url"]:
                    st.video(proj["audio_url"])
                else:
                    st.audio(link_stream_drive(proj["audio_url"]))
                    st.link_button("Abrir áudio no Google Drive", proj["audio_url"])
            else:
                st.info("Cole o link do áudio do projeto em `audio_url`.")

        with col_pdf:
            st.markdown("**📄 PDF / Guia do Projeto Trimestral**")
            if proj.get("pdf_url"):
                st.link_button(
                    "Abrir / Descarregar PDF do Projeto",
                    proj["pdf_url"],
                    use_container_width=True,
                )
            else:
                st.info("Cole o link do PDF do projeto em `pdf_url`.")

        st.divider()
        st.markdown("### 🗓️ Plano por Semanas e Checklist por Dias")
        semanas_lista = proj.get("semanas", [])
        if semanas_lista:
            col_nav_sem, col_conteudo_sem = st.columns([1, 2.2])

            with col_nav_sem:
                nomes_semanas = [s["semana"] for s in semanas_lista]
                semana_escolhida = st.radio(
                    "Escolha a semana:",
                    nomes_semanas,
                    key=f"radio_sem_{trimestre_sel}",
                )
                idx_sem = nomes_semanas.index(semana_escolhida)
                sem = semanas_lista[idx_sem]

            with col_conteudo_sem:
                with st.container(border=True):
                    st.markdown(f"#### {sem['semana']}")
                    if sem.get("resumo_semana"):
                        st.write(sem["resumo_semana"])
                    st.divider()
                    for idx_dia, d_item in enumerate(sem.get("dias", [])):
                        rotulo = f"**{d_item['dia']}** — {d_item['tarefa']}"
                        st.checkbox(
                            rotulo,
                            key=f"chk_{trimestre_sel}_{idx_sem}_{idx_dia}",
                        )
                        if d_item.get("detalhes"):
                            with st.expander("Ver sugestões de registo"):
                                st.markdown(d_item["detalhes"])

with aba_mentoria:
    st.subheader("Biblioteca de Gravações · Sessões ao Vivo")
    termo = st.text_input(
        "Pesquisar por tema, palavra-chave ou dúvida (ex: sono, limites, casa, rotinas):",
        placeholder="Escreva para filtrar as sessões...",
    ).strip().lower()

    for sessao in SESSOES_MENTORIA:
        marcas = sessao.get("marcas", [])
        texto_busca = f"{sessao['titulo']} {sessao['tema']} {sessao['resumo']} {' '.join(marcas)}".lower()
        if termo and termo not in texto_busca:
            continue

        with st.container(border=True):
            st.markdown(f"### {sessao['titulo']}")
            st.caption(f"{sessao['data']} · Eixo: {sessao['tema']}")
            st.write(sessao["resumo"])
            if sessao.get("video_url"):
                if "drive.google.com" in sessao["video_url"]:
                    components.iframe(link_preview_drive(sessao["video_url"]), height=360)
                    st.link_button("Abrir gravação no Google Drive", sessao["video_url"])
                else:
                    st.video(sessao["video_url"])
            else:
                st.info("Adicione o link do vídeo em `video_url` dentro de `SESSOES_MENTORIA`.")
            if marcas:
                st.markdown("**Momentos-chave e perguntas respondidas:**")
                for marca in marcas:
                    st.markdown(f"* {marca}")


def render_jogo_drag_drop(
    titulo: str,
    subtitulo: str,
    zonas: list[dict],
    cartoes: list[dict],
    nota_rodape: str,
    altura: int = 860,
):
    """Renderiza um jogo interativo drag-and-drop (e clique) em HTML/JS no Streamlit."""
    import json

    zonas_json = json.dumps(zonas, ensure_ascii=False)
    cartoes_json = json.dumps(cartoes, ensure_ascii=False)
    titulo_json = json.dumps(titulo, ensure_ascii=False)
    subtitulo_json = json.dumps(subtitulo, ensure_ascii=False)
    nota_json = json.dumps(nota_rodape, ensure_ascii=False)

    num_cols = max(1, min(len(zonas), 4))
    cols_css = f"repeat({num_cols}, minmax(0, 1fr))"
    span_pend = num_cols + 1

    html = f"""
    <!DOCTYPE html>
    <html lang="pt">
    <head>
      <meta charset="UTF-8" />
      <style>
        body {{
          font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
          background-color: #F4F1EC;
          color: #3A3531;
          margin: 0;
          padding: 12px;
        }}
        .header {{
          text-align: center;
          margin-bottom: 12px;
        }}
        .header h2 {{
          font-family: Georgia, serif;
          margin: 0 0 4px 0;
          color: #2E2A27;
          font-size: 1.35rem;
        }}
        .sub {{
          font-size: 0.88rem;
          color: #5E564F;
        }}
        .progresso {{
          font-size: 0.9rem;
          color: #6B625A;
          margin-top: 6px;
          font-weight: 600;
        }}
        .grid {{
          display: grid;
          grid-template-columns: {cols_css};
          gap: 10px;
          margin-bottom: 12px;
        }}
        .zona {{
          border-radius: 12px;
          padding: 10px;
          min-height: 150px;
          border: 2px dashed #C7BEB3;
          transition: border-color 0.15s, filter 0.15s;
        }}
        .zona.drag-over {{
          border-color: #2E2A27;
          filter: brightness(0.97);
        }}
        .zona-pendentes {{
          grid-column: 1 / {span_pend};
          background-color: #E9EDF3;
          min-height: 86px;
        }}
        .zona-titulo {{
          font-weight: 700;
          font-size: 0.88rem;
          letter-spacing: 0.03em;
          margin-bottom: 2px;
          color: #2E2A27;
        }}
        .zona-sub {{
          font-size: 0.74rem;
          color: #5E564F;
          margin-bottom: 8px;
        }}
        .lista-cartoes {{
          display: flex;
          flex-wrap: wrap;
          gap: 7px;
        }}
        .zona:not(.zona-pendentes) .lista-cartoes {{
          flex-direction: column;
        }}
        .cartao {{
          background-color: #FFFFFF;
          color: #20252B;
          border: 1px solid #C9C1B8;
          border-radius: 8px;
          padding: 7px 10px;
          font-size: 0.85rem;
          font-weight: 600;
          cursor: grab;
          user-select: none;
          box-shadow: 0 1px 2px rgba(0,0,0,0.05);
          line-height: 1.35;
        }}
        .cartao:active {{ cursor: grabbing; }}
        .cartao.selecionado {{
          outline: 2px solid #2E2A27;
          background-color: #FFF8DC;
        }}
        .botoes {{
          display: flex;
          justify-content: center;
          gap: 10px;
          margin: 12px 0;
          flex-wrap: wrap;
        }}
        button {{
          background-color: #2E2A27;
          color: #FAF8F5;
          border: none;
          border-radius: 8px;
          padding: 9px 18px;
          font-size: 0.9rem;
          font-weight: 600;
          cursor: pointer;
        }}
        button.secundario {{
          background-color: #FAF8F5;
          color: #2E2A27;
          border: 1px solid #C9C1B8;
        }}
        .feedback {{
          background-color: #FAF8F5;
          border: 1px solid #DFD8CE;
          border-radius: 10px;
          padding: 12px;
          font-size: 0.88rem;
          line-height: 1.5;
          display: none;
        }}
        .ok {{ color: #264227; font-weight: 700; }}
        .erro {{ color: #8A2C24; font-weight: 700; }}
        .nota {{
          margin-top: 10px;
          font-size: 0.82rem;
          color: #6B625A;
          font-style: italic;
        }}
        @media (max-width: 820px) {{
          .grid {{ grid-template-columns: 1fr; }}
          .zona-pendentes {{ grid-column: 1 / 2; }}
        }}
      </style>
    </head>
    <body>
      <div class="header">
        <h2 id="titulo"></h2>
        <div class="sub" id="subtitulo"></div>
        <div class="progresso" id="progresso"></div>
      </div>

      <div class="grid" id="grid">
        <div class="zona zona-pendentes" data-zona="PENDENTES">
          <div class="zona-titulo">PENDENTES</div>
          <div class="zona-sub">Arrasta um cartão ou clica nele e depois na coluna escolhida</div>
          <div class="lista-cartoes" id="zona-PENDENTES"></div>
        </div>
      </div>

      <div class="botoes">
        <button onclick="verificar()">Verificar respostas</button>
        <button class="secundario" onclick="recomecar()">Recomeçar</button>
      </div>

      <div class="feedback" id="feedback"></div>

      <script>
        const ZONAS = {zonas_json};
        const CARTOES = {cartoes_json};
        const TITULO = {titulo_json};
        const SUBTITULO = {subtitulo_json};
        const NOTA = {nota_json};

        document.getElementById("titulo").textContent = TITULO;
        document.getElementById("subtitulo").textContent = SUBTITULO;

        const gridEl = document.getElementById("grid");
        const nomesZona = {{ "PENDENTES": "Pendentes" }};
        ZONAS.forEach(z => {{
          nomesZona[z.id] = z.titulo;
          const div = document.createElement("div");
          div.className = "zona";
          div.setAttribute("data-zona", z.id);
          div.style.backgroundColor = z.cor;
          div.innerHTML = `
            <div class="zona-titulo">${{z.titulo}}</div>
            <div class="zona-sub">${{z.sub}}</div>
            <div class="lista-cartoes" id="zona-${{z.id}}"></div>
          `;
          gridEl.appendChild(div);
        }});

        let posicoes = {{}};
        let selecionado = null;
        let dragId = null;

        function render() {{
          ["PENDENTES", ...ZONAS.map(z => z.id)].forEach(zId => {{
            const container = document.getElementById("zona-" + zId);
            if (container) container.innerHTML = "";
          }});

          CARTOES.forEach((item, idx) => {{
            const z = posicoes[idx] || "PENDENTES";
            const el = document.createElement("div");
            el.className = "cartao" + (selecionado === idx ? " selecionado" : "");
            el.textContent = item.texto;
            el.draggable = true;

            el.addEventListener("dragstart", (e) => {{
              dragId = idx;
              e.dataTransfer.setData("text/plain", String(idx));
            }});

            el.addEventListener("click", (e) => {{
              e.stopPropagation();
              selecionado = (selecionado === idx) ? null : idx;
              render();
            }});

            document.getElementById("zona-" + z).appendChild(el);
          }});

          const total = Object.values(posicoes).filter(v => v && v !== "PENDENTES").length;
          document.getElementById("progresso").textContent = `${{total}} de ${{CARTOES.length}} cartões colocados`;
        }}

        document.querySelectorAll(".zona").forEach(zonaEl => {{
          const nome = zonaEl.getAttribute("data-zona");

          zonaEl.addEventListener("dragover", (e) => {{
            e.preventDefault();
            zonaEl.classList.add("drag-over");
          }});

          zonaEl.addEventListener("dragleave", () => {{
            zonaEl.classList.remove("drag-over");
          }});

          zonaEl.addEventListener("drop", (e) => {{
            e.preventDefault();
            zonaEl.classList.remove("drag-over");
            const raw = dragId !== null ? dragId : Number(e.dataTransfer.getData("text/plain"));
            if (!Number.isNaN(raw) && raw >= 0 && raw < CARTOES.length) {{
              posicoes[raw] = nome;
              dragId = null;
              selecionado = null;
              render();
            }}
          }});

          zonaEl.addEventListener("click", () => {{
            if (selecionado !== null) {{
              posicoes[selecionado] = nome;
              selecionado = null;
              render();
            }}
          }});
        }});

        function verificar() {{
          const fb = document.getElementById("feedback");
          const faltam = CARTOES.some((_, i) => !posicoes[i] || posicoes[i] === "PENDENTES");
          if (faltam) {{
            fb.style.display = "block";
            fb.innerHTML = "<span class='erro'>Ainda faltam cartões.</span> Coloca todos os cartões antes de verificar.";
            return;
          }}

          let pontos = 0;
          const linhas = CARTOES.map((item, i) => {{
            const escolha = posicoes[i];
            const acertou = escolha === item.certo;
            if (acertou) pontos++;
            const classe = acertou ? "ok" : "erro";
            const simbolo = acertou ? "✓" : "✗";
            const extra = item.extra ? `<br><span style="color:#6B625A;">${{item.extra}}</span>` : "";
            return (
              `<div><span class="${{classe}}">${{simbolo}}</span> <strong>${{item.texto}}</strong> ` +
              `· Escolheste: <em>${{nomesZona[escolha]}}</em> · Foco sugerido: <strong>${{nomesZona[item.certo]}}</strong><br>` +
              `<span style="color:#4A433D;">${{item.explicacao}}</span>${{extra}}</div>`
            );
          }});

          fb.style.display = "block";
          fb.innerHTML =
            `<div><strong>Alinhamento: ${{pontos}}/${{CARTOES.length}}</strong></div><br>` +
            linhas.join("<hr style='border:none;border-top:1px solid #EAE4DC;margin:6px 0;'>") +
            `<div class="nota">${{NOTA}}</div>`;
        }}

        function recomecar() {{
          posicoes = {{}};
          selecionado = null;
          const fb = document.getElementById("feedback");
          fb.style.display = "none";
          fb.innerHTML = "";
          render();
        }}

        render();
      </script>
    </body>
    </html>
    """
    components.html(html, height=altura, scrolling=True)




def render_jogo_poda(
    titulo: str,
    subtitulo: str,
    frases: list[dict],
    categorias: list[dict],
    altura: int = 1120,
):
    """Renderiza o jogo interativo Canteiro da Poda (separar partes de frases longas)."""
    import json

    frases_json = json.dumps(frases, ensure_ascii=False)
    cats_json = json.dumps(categorias, ensure_ascii=False)
    titulo_json = json.dumps(titulo, ensure_ascii=False)
    subtitulo_json = json.dumps(subtitulo, ensure_ascii=False)

    html = f"""
    <!DOCTYPE html>
    <html lang="pt">
    <head>
      <meta charset="UTF-8" />
      <style>
        body {{
          font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
          background-color: #F4F1EC;
          color: #3A3531;
          margin: 0;
          padding: 12px;
        }}
        .header {{
          text-align: center;
          margin-bottom: 14px;
        }}
        .header h2 {{
          font-family: Georgia, serif;
          margin: 0 0 4px 0;
          color: #2E2A27;
          font-size: 1.4rem;
        }}
        .sub {{
          font-size: 0.9rem;
          color: #5E564F;
        }}
        .barra-cats {{
          display: flex;
          flex-wrap: wrap;
          gap: 7px;
          justify-content: center;
          margin: 12px 0 14px 0;
          position: sticky;
          top: 0;
          background-color: #F4F1EC;
          padding: 8px 6px;
          z-index: 10;
          border-bottom: 1px solid #DFD8CE;
        }}
        .cat-btn {{
          border: 1.5px solid #8A8075;
          border-radius: 999px;
          padding: 6px 12px;
          font-size: 0.82rem;
          font-weight: 700;
          cursor: pointer;
          color: #2E2A27;
          transition: transform 0.1s, box-shadow 0.1s;
        }}
        .cat-btn.ativa {{
          outline: 2.5px solid #2E2A27;
          transform: translateY(-1px);
          box-shadow: 0 2px 6px rgba(0,0,0,0.12);
        }}
        .frase-card {{
          background-color: #FAF8F5;
          border: 1px solid #DFD8CE;
          border-radius: 12px;
          padding: 12px 14px;
          margin-bottom: 10px;
        }}
        .frase-topo {{
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 8px;
          gap: 8px;
          flex-wrap: wrap;
        }}
        .frase-num {{
          font-size: 0.78rem;
          font-weight: 700;
          text-transform: uppercase;
          letter-spacing: 0.06em;
          color: #6B625A;
        }}
        .btn-limpar {{
          background-color: transparent;
          color: #6B625A;
          border: 1px solid #D5CEC4;
          border-radius: 6px;
          padding: 3px 9px;
          font-size: 0.76rem;
          cursor: pointer;
        }}
        .partes-wrap {{
          display: flex;
          flex-wrap: wrap;
          gap: 6px;
          line-height: 1.6;
        }}
        .parte-chip {{
          border: 1px solid #C9C1B8;
          border-radius: 8px;
          padding: 6px 10px;
          font-size: 0.86rem;
          cursor: pointer;
          user-select: none;
          background-color: #FFFFFF;
          color: #2E2A27;
          transition: filter 0.12s;
        }}
        .parte-chip:hover {{
          filter: brightness(0.97);
        }}
        .parte-tag {{
          display: inline-block;
          margin-left: 6px;
          font-size: 0.72rem;
          font-weight: 700;
          padding: 1px 6px;
          border-radius: 999px;
          background-color: rgba(46, 42, 39, 0.12);
        }}
        .botoes {{
          display: flex;
          justify-content: center;
          gap: 10px;
          margin: 16px 0 12px 0;
          flex-wrap: wrap;
        }}
        .btn-acao {{
          background-color: #2E2A27;
          color: #FAF8F5;
          border: none;
          border-radius: 8px;
          padding: 9px 18px;
          font-size: 0.9rem;
          font-weight: 600;
          cursor: pointer;
        }}
        .btn-acao.sec {{
          background-color: #FAF8F5;
          color: #2E2A27;
          border: 1px solid #C9C1B8;
        }}
        .feedback {{
          background-color: #FAF8F5;
          border: 1px solid #DFD8CE;
          border-radius: 12px;
          padding: 14px;
          font-size: 0.88rem;
          line-height: 1.55;
          display: none;
        }}
        .ok {{ color: #264227; font-weight: 700; }}
        .erro {{ color: #8A2C24; font-weight: 700; }}
        .badge-tipo {{
          display: inline-block;
          font-size: 0.76rem;
          font-weight: 700;
          padding: 2px 8px;
          border-radius: 999px;
          margin-bottom: 6px;
        }}
      </style>
    </head>
    <body>
      <div class="header">
        <h2 id="titulo"></h2>
        <div class="sub" id="subtitulo"></div>
        <div class="sub" id="progresso" style="margin-top:6px; font-weight:600;"></div>
      </div>

      <div class="barra-cats" id="barra-cats"></div>
      <div id="lista-frases"></div>

      <div class="botoes">
        <button class="btn-acao" onclick="verificarPoda()">Podar e verificar</button>
        <button class="btn-acao sec" onclick="recomecarPoda()">Recomeçar</button>
      </div>

      <div class="feedback" id="feedback"></div>

      <script>
        const FRASES = {frases_json};
        const CATS = {cats_json};
        const TITULO = {titulo_json};
        const SUBTITULO = {subtitulo_json};

        document.getElementById("titulo").textContent = TITULO;
        document.getElementById("subtitulo").textContent = SUBTITULO;

        const catMap = {{}};
        CATS.forEach(c => catMap[c.id] = c);

        let catAtiva = CATS[0].id;
        // escolhas[fraseIdx][parteIdx] = catId | null
        let escolhas = FRASES.map(f => f.partes.map(() => null));

        function renderBarraCats() {{
          const barra = document.getElementById("barra-cats");
          barra.innerHTML = "";
          CATS.forEach(c => {{
            const btn = document.createElement("button");
            btn.type = "button";
            btn.className = "cat-btn" + (catAtiva === c.id ? " ativa" : "");
            btn.style.backgroundColor = c.cor;
            btn.textContent = c.label;
            btn.onclick = () => {{
              catAtiva = c.id;
              renderBarraCats();
            }};
            barra.appendChild(btn);
          }});
        }}

        function renderFrases() {{
          const cont = document.getElementById("lista-frases");
          cont.innerHTML = "";
          let classificadas = 0;
          let totalPartes = 0;

          FRASES.forEach((f, fIdx) => {{
            const card = document.createElement("div");
            card.className = "frase-card";

            const topo = document.createElement("div");
            topo.className = "frase-topo";
            topo.innerHTML = `<span class="frase-num">Frase ${{fIdx + 1}}</span>`;

            const btnLimpar = document.createElement("button");
            btnLimpar.type = "button";
            btnLimpar.className = "btn-limpar";
            btnLimpar.textContent = "Limpar frase";
            btnLimpar.onclick = () => {{
              escolhas[fIdx] = f.partes.map(() => null);
              renderFrases();
            }};
            topo.appendChild(btnLimpar);
            card.appendChild(topo);

            const wrap = document.createElement("div");
            wrap.className = "partes-wrap";

            f.partes.forEach((p, pIdx) => {{
              totalPartes++;
              const sel = escolhas[fIdx][pIdx];
              if (sel) classificadas++;
              const chip = document.createElement("div");
              chip.className = "parte-chip";
              if (sel && catMap[sel]) {{
                chip.style.backgroundColor = catMap[sel].cor;
                chip.style.borderColor = "#2E2A27";
                chip.innerHTML = `${{p.texto}} <span class="parte-tag">${{catMap[sel].curto}}</span>`;
              }} else {{
                chip.textContent = p.texto;
              }}
              chip.onclick = () => {{
                escolhas[fIdx][pIdx] = (escolhas[fIdx][pIdx] === catAtiva) ? null : catAtiva;
                renderFrases();
              }};
              wrap.appendChild(chip);
            }});

            card.appendChild(wrap);
            cont.appendChild(card);
          }});

          document.getElementById("progresso").textContent =
            `${{classificadas}} de ${{totalPartes}} partes classificadas · Ferramenta ativa: ${{catMap[catAtiva].label}}`;
        }}

        function verificarPoda() {{
          const fb = document.getElementById("feedback");
          let certas = 0;
          let total = 0;

          const blocos = FRASES.map((f, fIdx) => {{
            let fCertas = 0;
            const linhasPartes = f.partes.map((p, pIdx) => {{
              total++;
              const esc = escolhas[fIdx][pIdx];
              const ok = esc === p.tipo;
              if (ok) {{ certas++; fCertas++; }}
              const escLabel = esc && catMap[esc] ? catMap[esc].label : "Sem marcação";
              const certoLabel = catMap[p.tipo].label;
              return `<li><span class="${{ok ? 'ok' : 'erro'}}">${{ok ? '✓' : '✗'}}</span> ` +
                     `<em>"${{p.texto}}"</em> → Escolheste: <strong>${{escLabel}}</strong> · Certo: <strong>${{certoLabel}}</strong></li>`;
            }}).join("");

            let tipoBadge = "";
            if (f.perfil === "perfeita") {{
              tipoBadge = `<span class="badge-tipo" style="background:#DCE7DC;color:#264227;">Frase bem construída</span>`;
            }} else if (f.perfil === "desajustada") {{
              tipoBadge = `<span class="badge-tipo" style="background:#EAD8D5;color:#632C26;">Frase desajustada</span>`;
            }} else {{
              tipoBadge = `<span class="badge-tipo" style="background:#F8D49C;color:#4A3514;">Frase comum a podar</span>`;
            }}

            return `<div>${{tipoBadge}} <strong>Frase ${{fIdx + 1}}</strong> (${{fCertas}}/${{f.partes.length}} partes)<br>` +
                   `<ul style="margin:4px 0 6px 18px;">${{linhasPartes}}</ul>` +
                   `<div style="color:#4A433D;">${{f.comentario}}</div></div>`;
          }});

          fb.style.display = "block";
          fb.innerHTML =
            `<div><strong>Pontuação total da poda: ${{certas}}/${{total}} partes alinhadas</strong></div><br>` +
            blocos.join("<hr style='border:none;border-top:1px solid #EAE4DC;margin:8px 0;'>");
        }}

        function recomecarPoda() {{
          escolhas = FRASES.map(f => f.partes.map(() => null));
          const fb = document.getElementById("feedback");
          fb.style.display = "none";
          fb.innerHTML = "";
          renderFrases();
        }}

        renderBarraCats();
        renderFrases();
      </script>
    </body>
    </html>
    """
    components.html(html, height=altura, scrolling=True)


with aba_canteiro:
    st.subheader("🌿 Canteiro · Zona para Treinar com Jogos de Parentalidade, para que a Delicia de viver em família comece a florir")

    jogo_sel = st.radio(
        "Escolha o canteiro:",
        [
            "🌱 Canteiro do Comportamento",
            "🦉 Canteiro da Sábio",
            "💡 Canteiro Ah ah",
            "🔄 Canteiro Refoco",
            "✂️ Canteiro da Poda",
        ],
        horizontal=True,
        key="barra_canteiros",
    )

    if jogo_sel == "🌱 Canteiro do Comportamento":
        zonas_comp = [
            {"id": "VALIDAR", "titulo": "VALIDAR", "sub": "Acolher a emoção (antes «NÃO»)", "cor": "#DCE7DC"},
            {"id": "REDIRECIONAR", "titulo": "REDIRECIONAR COMPORTAMENTO", "sub": "Canalizar com segurança", "cor": "#E3ECF0"},
            {"id": "CONSEQUENCIA", "titulo": "CONSEQUÊNCIA LÓGICA", "sub": "Limite claro ligado ao ato (antes «SIM»)", "cor": "#F8D49C"},
        ]
        cartoes_comp = [
            {"texto": "Apesar dos avisos, não desliga a televisão", "certo": "VALIDAR", "explicacao": "Acolher a frustração e manter um limite claro.", "extra": "Alternativa: Lembra-te que o Limite podes ser tu: Desligas tu a televisão, ou desligo eu, és tu que escolhes.."},
            {"texto": "Crise emocional depois da escola", "certo": "VALIDAR", "explicacao": "Oferecer descanso, presença e apoio emocional.", "extra": "Alternativa: espaço calmo, ou movimento para o corpo, água ou colo, durante um tempo limitado, para depois começar  a brincar ou fazer os TPC's, ou fazer as tarefas da casa."},
            {"texto": "Resistir à cadeira do carro", "certo": "CONSEQUENCIA", "explicacao": "A viagem só arranca com o cinto bem colocado.", "extra": "Alternativa: Validar o desconforto e até fazer conneção (brincar ou contar uma história de segurança) sem negociar segurança. Deixar chorar se necessário, validando como é difícil, e apertar o cinto, pois é inegociável."},
            {"texto": "Birras", "certo": "VALIDAR", "explicacao": "A emoção não precisa de ser interrompida; garantir segurança.", "extra": "Alternativa: redirecionar se houver risco."},
            {"texto": "Discussões por brinquedos", "certo": "VALIDAR", "explicacao": "Dar espaço para negociar, intervindo se houver agressão.", "extra": "Alternativa: troca ou pausa temporária."},
            {"texto": "Atirar um brinquedo", "certo": "REDIRECIONAR", "explicacao": "Intervir se houver risco e ensinar formas seguras (ex.: almofada).", "extra": "Consequência lógica: pousar o brinquedo até haver cuidado: ensina a redirecionar o comportamento que queremos ver mais no futuro."},
            {"texto": "Fugir a correr", "certo": "CONSEQUENCIA", "explicacao": "Intervir de imediato; voltar à mão ou carrinho em segurança.", "extra": "Alternativa: espaço fechado para correr e treinar muitas vezes o parar quando é chamado antes de ir para a rua."},
            {"texto": "Bater num irmão", "certo": "REDIRECIONAR", "explicacao": "Parar a agressão e proteger; treinar pedir «chega» ou afastar ou mesmo abraçar-se para conter-se.", "extra": "Consequência lógica: reparação simples quando calmos."},
            {"texto": "Não arrumar", "certo": "CONSEQUENCIA", "explicacao": "Próxima atividade só começa após arrumar o essencial.", "extra": "Alternativa: pedido pequeno e concreto."},
            {"texto": "Gritar em público", "certo": "REDIRECIONAR", "explicacao": "Ajudar a Notar o contexto e Ajudar a regular conforme o contexto (ex.: baixar o tom).", "extra": "Alternativa: validar a vontade de ser ouvido + formas mais apropriadas de comportamento em que se ouve a voz da criança e todos continuam a ser ouvidos nas suas conversas."},
        ]
        render_jogo_drag_drop(
            titulo="Como responder a cada momento?",
            subtitulo="Escolhe entre Validar a emoção, Redirecionar Comportamento e Haver uma Consequência",
            zonas=zonas_comp,
            cartoes=cartoes_comp,
            nota_rodape="Nota: não é uma regra clínica ou universal. A segurança e o contexto vêm primeiro.",
            altura=860,
        )

    elif jogo_sel == "🦉 Canteiro da Sábio":
        zonas_sabio = [
            {"id": "EMOCAO", "titulo": "EMOÇÃO", "sub": "Sentimento interno / reação corporal", "cor": "#DCE7DC"},
            {"id": "COMPORTAMENTO", "titulo": "COMPORTAMENTO", "sub": "Ação observável / o que se faz", "cor": "#F8D49C"},
        ]
        cartoes_sabio = [
            {"texto": "Frustração por a torre cair", "certo": "EMOCAO", "explicacao": "É um estado emocional interno, não uma falta de educação. Deixar sair a frutação, por choro, movimento, e depois de validar que é normal ficar frustado, redirecionar para tentar de novo, e assim ganhar resiliência."},
            {"texto": "Atirar os blocos pelo ar ao brincar e parte algo", "certo": "COMPORTAMENTO", "explicacao": "É a ação física que precisa de limite ou redirecionamento."},
            {"texto": "Medo do escuro ao deitar", "certo": "EMOCAO", "explicacao": "Emoção legítima que pede acolhimento e previsibilidade; connectar sempre que necessário."},
            {"texto": "Chamar nomes ao irmão, porque ele tem um brinquedo com que a criança quier brincar", "certo": "COMPORTAMENTO", "explicacao": "Comportamento verbal que pode ser corrigido para o que se quer, sem atacar a identidade do mano, pois isso magoa o mano e não se obtem o que se quer."},
            {"texto": "Vergonha por errar em público", "certo": "EMOCAO", "explicacao": "Sentimento de exposição; não se resolve com humilhação."},
            {"texto": "Esconder-se atrás do sofá", "certo": "COMPORTAMENTO", "explicacao": "Estratégia visível de proteção ou recuo."},
            {"texto": "Pedir muitas coisas no supermercado e começar a fazer uma birra no final", "certo": "EMOCAO", "explicacao": "Provável estado de saturação do sistema nervoso. Manter o Limite e sair para regular."},
            {"texto": "Interromper as conversas de adultos", "certo": "COMPORTAMENTO", "explicacao": "Redirecionar o comportamento para controle de impulsos, colocando a sua mão sobre a do adulto até o adulto deixar de falar e dar-lhe a palavra."},
        ]
        render_jogo_drag_drop(
            titulo="Emoção ou Comportamento?",
            subtitulo="Separa o que a criança sente (emoção) do que a criança faz (comportamento).",
            zonas=zonas_sabio,
            cartoes=cartoes_sabio,
            nota_rodape="Dica da Sábio: todas as emoções são válidas; nem todos os comportamentos são aceitáveis.",
            altura=760,
        )

    elif jogo_sel == "💡 Canteiro Ah ah":
        zonas_ahah = [
            {"id": "REDIRECIONAR", "titulo": "REDIRECIONAMENTO", "sub": "Canaliza para ação segura", "cor": "#DCE7DC"},
            {"id": "LOGICA", "titulo": "CONSEQUÊNCIA LÓGICA", "sub": "Ligada ao ato e proporcional", "cor": "#E3ECF0"},
            {"id": "DESPROPORCIONAL", "titulo": "CONSEQUÊNCIA DESPROPORCIONADA", "sub": "Castigo fora do contexto", "cor": "#F8D49C"},
            {"id": "IDENTIDADE", "titulo": "ATAQUE À IDENTIDADE / COACH", "sub": "Rótulo ou treino de alternativa", "cor": "#EAD8D5"},
            {"id": "TREINO", "titulo": "COACH", "sub": "Treino de alternativa", "cor": "#EAD8D9"},
        ]
        cartoes_ahah = [
            {"texto": "«A parede não é para pintar; aqui tens uma folha gigante.»", "certo": "REDIRECIONAR", "explicacao": "Mantém o limite e oferece uma saída concreta."},
            {"texto": "«Se sujaste o chão com sumo, vamos buscar o pano juntos, para poderes limpar.»", "certo": "LOGICA", "explicacao": "Reparação direta e proporcional ao ocorrido."},
            {"texto": "«Ficas sem festa de anos no sábado por não arrumares o quarto.»", "certo": "DESPROPORCIONAL", "explicacao": "Sem relação lógica com o comportamento."},
            {"texto": "«És mesmo teimoso e egoísta, nunca aprendes.»", "certo": "IDENTIDADE", "explicacao": "Ataque à identidade (rótulo que gera vergonha). Para, Larga o rótulo, Respira e Redireciona o teu pensamento para ensinares empatia antes de emprestar algo."},
            {"texto": "«Da próxima vez que quiseres a bola, pede «emprestas?» ou espera a tua vez.»", "certo": "TREINO", "explicacao": "Treino/coach de alternativa (duas alternativas neste caso, mas às vezes não há negociação."},
            {"texto": "«Telémoveis pousados na bancada antes de iniciar o jantar.»", "certo": "TREINO", "explicacao": "Limite claro ligado à transição."},
            {"texto": "«Em vez de bater, podes carimbar com força esta almofada.»", "certo": "REDIRECIONAR", "explicacao": "Redireciona a descarga física."},
            {"texto": "«Queimaste um mês de mesada por um copo partido.»", "certo": "DESPROPORCIONAL", "explicacao": "Acidente tratado como falta moral grave."},
        ]
        render_jogo_drag_drop(
            titulo="Identifica Reações desproporcionadas ou Ações para aprendizagem",
            subtitulo="Todas os 'maus' comportamentos são oportunidades para Treinar uma competência.",
            zonas=zonas_ahah,
            cartoes=cartoes_ahah,
            nota_rodape="Dica: sempre que se reduz uma criança a um rótulo (normalemnte um adjetivo 'negativo'), é uma reação que impede a aprendizagem. As crianças nascem com todas as emoções e nenhuma competência. Nós estamos lá para os ensinar e treinar nas competências que lhes vão ser úteis com as suas emoções",
            altura=920,
        )

    elif jogo_sel == "🔄 Canteiro Refoco":
        zonas_refoco = [
            {"id": "PENSAMENTO_AUTO", "titulo": "PENSAMENTO AUTOMÁTICO", "sub": "Leitura rápida sob stress", "cor": "#EAD8D5"},
            {"id": "REFOCO", "titulo": "PENSAMENTO ÚTIL", "sub": "Perspetiva que abre espaço", "cor": "#DCE7DC"},
        ]
        cartoes_refoco = [
            {"texto": "«Está a fazer isto de propósito para me tirar do sério.»", "certo": "PENSAMENTO_AUTO", "explicacao": "Pressupõe intenção hostil; aumenta a reatividade. Para, e larga este Pressuposto e redireciona para : A minha criança não me está a dar um mau bocado, está a PASSAR por um mau bocado."},
            {"texto": "«Está cansado e sem recursos; precisa de validação + limite calmo.»", "certo": "REFOCO", "explicacao": "Separa imaturidade de maldade e redireciona para Aprendizagem"},
            {"texto": "«Se eu ceder agora, vai ser um mimado para sempre.»", "certo": "PENSAMENTO_AUTO", "explicacao": "Catastrofiza o futuro a partir de um momento. Isto, não é uma mergência, é uma oportunidade de aprendizagem."},
            {"texto": "«Posso acolher o sentimento e manter a regra, mesmo que haja drama.»", "certo": "REFOCO", "explicacao": "Une firmeza e ligação. O drama das crianças (também conhecidas como 'emoções e sentimentos' são normais. Nós mantemos a autoridade com o drama das crianças."},
            {"texto": "«Falhei como mãe porque houve gritos hoje.»", "certo": "PENSAMENTO_AUTO", "explicacao": "Culpa global que paralisa a reparação. Precisamos tanto de culpa, com um GPS! Não precisamos de todo, ela aparece para redirecionar o nosso comportamento e aprendermos as nossas reações e sabermos reparar."},
            {"texto": "«Perdi a paciência; posso reparar e voltar a tentar.»", "certo": "REFOCO", "explicacao": "Modela responsabilidade relacional, que é o mais delicioso e forticante comportamento humano."},
            {"texto": "«Ele nunca vai conseguir vestir-se sozinho.»", "certo": "PENSAMENTO_AUTO", "explicacao": "Generalização rígida: Enviasamentos Tudo ou Nada, sempre Nunca, são sempre para desconfiar. Substituir por 'Ainda' ou 'Às vezes', respirar fundo e redirecionar para o próximo pequeno passo de Aprendizagem."},
            {"texto": "«Ainda está a aprender esta sequência; um passo de cada vez.»", "certo": "REFOCO", "explicacao": "Foca o processo de desenvolvimento. Dar reformço possitivo sempre que se conseguir alcançar a aprendizagem."},
        ]
        render_jogo_drag_drop(
            titulo="Refoco · Pensamento automático vs. Pensamento útil",
            subtitulo="Reconhece o que passa pela cabeça antes de responder e treina o refoco ou seja o Pensamento útil.",
            zonas=zonas_refoco,
            cartoes=cartoes_refoco,
            nota_rodape="Nota: Os pensamentos estão sempre por trás de sentimentos. Muda o pensamento, mudas como te sentes e ages mais alinhada com os teus valores.",
            altura=780,
        )


    else:
        cats_poda = [
            {"id": "VALIDACAO", "label": "Validação", "curto": "Validação", "cor": "#DCE7DC"},
            {"id": "COMPORTAMENTO", "label": "Comportamento", "curto": "Comportamento", "cor": "#E3ECF0"},
            {"id": "PEDIDO", "label": "Pedido", "curto": "Pedido", "cor": "#D4CFA9"},
            {"id": "LIMITE", "label": "Limite", "curto": "Limite", "cor": "#F8D49C"},
            {"id": "ROTULO", "label": "Rótulo / Identidade", "curto": "Rótulo", "cor": "#EAD8D5"},
            {"id": "CONSEQUÊNCIA", "label": "consequência", "curto": "Rótulo", "cor": "#EAD8D9"}
        ]
        frases_poda = [
            {
                "perfil": "perfeita",
                "partes": [
                    {"texto": "Eu sei que querias continuar a construir a torre", "tipo": "VALIDACAO"},
                    {"texto": "e que ela caiu quando bateste com o cotovelo,", "tipo": "COMPORTAMENTO"},
                    {"texto": "mas agora é hora de arrumar as peças antes do jantar;", "tipo": "LIMITE"},
                    {"texto": "podes pôr os blocos vermelhos na caixa.", "tipo": "PEDIDO"},
                ],
                "comentario": "Equilíbrio sólido: valida a emoção, descreve o comportamento sem culpa, sustenta o limite e faz um pedido claro.",
            },
            {
                "perfil": "perfeita",
                "partes": [
                    {"texto": "Faz sentido estares exausta depois da escola", "tipo": "VALIDACAO"},
                    {"texto": "e deixares a mochila para o meio do corredor, parece a solução mais rápida,", "tipo": "COMPORTAMENTO"},
                    {"texto": "mas passagem tem de ficar livre por segurança;", "tipo": "LIMITE"},
                    {"texto": "por isso, ou encostas a mochila à parede ou levas para o quarto. A escolha é tua.", "tipo": "PEDIDO"},
                ],
                "comentario": "Exemplo muito limpo: acolhe o cansaço, nomeia o facto e oferece escolha dentro do limite.",
            },
            {
                "perfil": "perfeita",
                "partes": [
                    {"texto": "Compreendo que queiras chegar ao fim do jogo de ecrã", "tipo": "VALIDACAO"},
                    {"texto": "e por isso respondeste a gritar, quando o temporizador toca a meio da partida,", "tipo": "COMPORTAMENTO"},
                    {"texto": "mas agora é hora do jogo desligar para o cérebro descansar,", "tipo": "LIMITE"},
                    {"texto": "Podes pedir reformular a frase do pedido à mãe sem gritar, com voz composta 'Mãe, posso chegar ao fim desta partida e depois desligar?', caso contrário eu terei de desligar o jogo", "tipo": "PEDIDO" "CONSEQUÊNCIA"},
                ],
                "comentario": "Boa estrutura: não negocia o limite e dá envolvimento respeitoso na transição, com reformulação.",
            },
            {
                "perfil": "desajustada",
                "partes": [
                    {"texto": "Se não paras de chorar por causa desse copo partido,", "tipo": "ROTULO"},
                    {"texto": "és mesmo um ingrato e um mimado sem vergonha,", "tipo": "ROTULO"},
                    {"texto": "por isso vais já para o quarto de castigo", "tipo": "LIMITE"},
                    {"texto": "e não abres a boca até pedires desculpa!", "tipo": "PEDIDO"},
                ],
                "comentario": "Frase desajustada: ataca a identidade, invalida o choro e usa castigo/exigência de desculpa em vez de regulação.",
            },
            {
                "perfil": "comum",
                "partes": [
                    {"texto": "Eu sei que estás chateado por perderes o jogo,", "tipo": "VALIDACAO"},
                    {"texto": "mas és um mau perdedor quando atiras o comando;", "tipo": "ROTULO"},
                    {"texto": "não se atiram comandos ao chão,", "tipo": "LIMITE"},
                    {"texto": "vai já buscar a vassoura e limpa o comando partido.", "tipo": "PEDIDO" "CONSEQUÊNCIA"},
                ],
                "comentario": "Muito comum: começa bem na validação, mas escorrega para o rótulo ('mau perdedor') em vez de descrever o ato. Bom pedido, como consequência lógica de ter partido o comando",
            },
            {
                "perfil": "comum",
                "partes": [
                    {"texto": "É normal quereres ficar na banheira,", "tipo": "VALIDACAO"},
                    {"texto": "mas és sempre tão teimoso à hora de sair", "tipo": "ROTULO"},
                    {"texto": "que a água já está fria;", "tipo": "CONSEQUÊNCIA"},
                    {"texto": "puxa já a rolha para fora.", "tipo": "PEDIDO"},
                ],
                "comentario": "A poda: o 'sempre tão teimoso' cola um rótulo à criança; Falta um limite de tempo/temperatura, que devia ser mais explícito, para que os pais pudessem agir de forma mais clara.",
            },
            {
                "perfil": "comum",
                "partes": [
                    {"texto": "Percebo que não gostes de brócolos,", "tipo": "VALIDACAO"},
                    {"texto": "mas cuspir comida para o prato do irmão é nojento,", "tipo": "ROTULO"},
                    {"texto": "a comida fica no teu prato,", "tipo": "LIMITE"},
                    {"texto": "come pelo menos um bróculo para que a tua boca conheça o sabor, para se ir habituando.", "tipo": "PEDIDO"},
                ],
                "comentario": "A poda: o comportamento é cuspir para o prato do irmão; 'nojento' rotula, e forçar garfadas costuma gerar luta de poder. Pode se explicar que é um comportamento inadequado.",
            },
            {
                "perfil": "comum",
                "partes": [
                    {"texto": "Eu sei que tens pressa de sair,", "tipo": "VALIDACAO"},
                    {"texto": "mas andas sempre às aranhas a calçar os sapatos,", "tipo": "ROTULO"},
                    {"texto": "temos de sair daqui a dois minutos;", "tipo": "LIMITE"},
                    {"texto": "podes pôr calçar o pé esquerdo agora?", "tipo": "PEDIDO"},
                ],
                "comentario": "A poda: 'andas sempre às aranhas' é um rótulo confuso, pois não explica à criança o que ela precisa de fazer para progredir para a próxima parte da terefa; manter o limite de saída e o pedido curto funciona melhor.",
            },
            {
                "perfil": "comum",
                "partes": [
                    {"texto": "Está bem, eu sei que querias o gelado maior,", "tipo": "VALIDACAO"},
                    {"texto": "mas és um egoísta quando não divides com a mana,", "tipo": "ROTULO"},
                    {"texto": "hoje só há uma taça por pessoa,", "tipo": "LIMITE"},
                    {"texto": "dá-lhe já metade da tua.", "tipo": "PEDIDO"},
                ],
                "comentario": "A poda: rotula de 'egoísta' por não partilhar algo seu; a partilha forçada raramente ensina generosidade. Sem querer os pais estão a reforçar o desjuste do comportamento da criança.",
            },
            {
                "perfil": "comum",
                "partes": [
                    {"texto": "Eu percebo que estás cansado de escrever,", "tipo": "VALIDACAO"},
                    {"texto": "mas és um preguiçoso e deixas tudo a meio,", "tipo": "ROTULO"},
                    {"texto": "o caderno fecha quando acaba a ficha,", "tipo": "LIMITE"},
                    {"texto": "termina estas duas linhas já.", "tipo": "PEDIDO"},
                ],
                "comentario": "A poda: 'preguiçoso' ataca a identidade; separar o cansaço/comportamento ajuda a manter o foco sem vergonha.",
            },
        ]
        render_jogo_poda(
            titulo="Canteiro da Poda · Separar partes de frases longas",
            subtitulo="Seleciona uma ferramenta no topo e clica em cada segmento para identificar Validação, Comportamento, Pedido, Limite ou Rótulo.",
            frases=frases_poda,
            categorias=cats_poda,
            altura=1160,
        )

with aba_flor_nia:
    st.subheader("Brevemente! O Ninho e a Tânia no teu bolso! Estamos só a treinar a IA com as vossas perguntas e as minhas respostas!")

with aba_info:
    st.subheader("Modalidades e Estrutura do Programa NINHO")
    c1, c2 = st.columns(2)
    with c1:
        with st.container(border=True):
            st.markdown("### Ninho · 50€/mês (Online)")
            st.markdown("* 1 áudio temático mensal + PDF de apoio")
            st.markdown("* 2 sessões de mentoria/coaching de grupo mensais")
            st.markdown("* 1 projeto sazonal por trimestre")
            st.markdown("* Comunidade")
    with c2:
        with st.container(border=True):
            st.markdown("### Ninho+ · 150€/mês (Online + 2h presenciais)")
            st.markdown("* Tudo o que está incluído na modalidade Ninho")
            st.markdown("* 2 horas presenciais mensais")
    st.caption("Contacto: remediodefamilia@gmail.com")
