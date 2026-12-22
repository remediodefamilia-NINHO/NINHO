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

with aba_canteiro:
    st.subheader("🌿 Canteiro · Desafio de Parentalidade")
    st.caption(
        "Arrasta os cartões para Validar, Redirecionar comportamento ou Consequência lógica — "
        "ou clica num cartão e depois numa coluna."
    )

    jogo_canteiro_html = """
    <!DOCTYPE html>
    <html lang="pt">
    <head>
      <meta charset="UTF-8" />
      <style>
        body {
          font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
          background-color: #F4F1EC;
          color: #3A3531;
          margin: 0;
          padding: 12px;
        }
        .header {
          text-align: center;
          margin-bottom: 10px;
        }
        .header h2 {
          font-family: Georgia, serif;
          margin: 0 0 4px 0;
          color: #2E2A27;
        }
        .progresso {
          font-size: 0.9rem;
          color: #6B625A;
          margin-top: 4px;
        }
        .grid {
          display: grid;
          grid-template-columns: repeat(3, 1fr);
          gap: 12px;
          margin-bottom: 12px;
        }
        .zona {
          border-radius: 12px;
          padding: 10px;
          min-height: 150px;
          border: 2px dashed #C7BEB3;
          transition: background-color 0.15s, border-color 0.15s;
        }
        .zona.drag-over {
          border-color: #5E564F;
          filter: brightness(0.97);
        }
        .zona-pendentes {
          grid-column: 1 / 4;
          background-color: #E9EDF3;
          min-height: 88px;
        }
        .zona-validar { background-color: #DCE7DC; }
        .zona-redirecionar { background-color: #E3ECF0; }
        .zona-consequencia { background-color: #F8D49C; }
        .zona-titulo {
          font-weight: bold;
          font-size: 0.92rem;
          letter-spacing: 0.04em;
          margin-bottom: 2px;
          color: #2E2A27;
        }
        .zona-sub {
          font-size: 0.76rem;
          color: #5E564F;
          margin-bottom: 8px;
        }
        .lista-cartoes {
          display: flex;
          flex-wrap: wrap;
          gap: 8px;
        }
        .zona-validar .lista-cartoes,
        .zona-redirecionar .lista-cartoes,
        .zona-consequencia .lista-cartoes {
          flex-direction: column;
        }
        .cartao {
          background-color: #FFFFFF;
          color: #20252B;
          border: 1px solid #C9C1B8;
          border-radius: 8px;
          padding: 8px 12px;
          font-size: 0.9rem;
          font-weight: 600;
          cursor: grab;
          user-select: none;
          box-shadow: 0 1px 2px rgba(0,0,0,0.05);
        }
        .cartao:active { cursor: grabbing; }
        .cartao.selecionado {
          outline: 2px solid #2E2A27;
          background-color: #FFF8DC;
        }
        .botoes {
          display: flex;
          justify-content: center;
          gap: 10px;
          margin: 12px 0;
        }
        button {
          background-color: #2E2A27;
          color: #FAF8F5;
          border: none;
          border-radius: 8px;
          padding: 9px 18px;
          font-size: 0.9rem;
          font-weight: 600;
          cursor: pointer;
        }
        button.secundario {
          background-color: #FAF8F5;
          color: #2E2A27;
          border: 1px solid #C9C1B8;
        }
        .feedback {
          background-color: #FAF8F5;
          border: 1px solid #DFD8CE;
          border-radius: 10px;
          padding: 12px;
          font-size: 0.9rem;
          line-height: 1.55;
          display: none;
        }
        .ok { color: #264227; font-weight: 600; }
        .erro { color: #8A2C24; font-weight: 600; }
        .nota {
          margin-top: 8px;
          font-size: 0.82rem;
          color: #6B625A;
          font-style: italic;
        }
        @media (max-width: 780px) {
          .grid { grid-template-columns: 1fr; }
          .zona-pendentes { grid-column: 1 / 2; }
        }
      </style>
    </head>
    <body>
      <div class="header">
        <h2>Como responder a cada momento?</h2>
        <div class="progresso" id="progresso">0 de 10 situações colocadas</div>
      </div>

      <div class="grid">
        <div class="zona zona-pendentes" data-zona="PENDENTES">
          <div class="zona-titulo">PENDENTES</div>
          <div class="zona-sub">Escolhe uma hipótese para cada cartão</div>
          <div class="lista-cartoes" id="zona-PENDENTES"></div>
        </div>
        <div class="zona zona-validar" data-zona="VALIDAR">
          <div class="zona-titulo">VALIDAR</div>
          <div class="zona-sub">Acolher a emoção (antes era «NÃO»)</div>
          <div class="lista-cartoes" id="zona-VALIDAR"></div>
        </div>
        <div class="zona zona-redirecionar" data-zona="REDIRECIONAR">
          <div class="zona-titulo">REDIRECIONAR COMPORTAMENTO</div>
          <div class="zona-sub">Canalizar a energia com segurança</div>
          <div class="lista-cartoes" id="zona-REDIRECIONAR"></div>
        </div>
        <div class="zona zona-consequencia" data-zona="CONSEQUENCIA">
          <div class="zona-titulo">CONSEQUÊNCIA LÓGICA</div>
          <div class="zona-sub">Limite claro e ligado ao ato (antes era «SIM»)</div>
          <div class="lista-cartoes" id="zona-CONSEQUENCIA"></div>
        </div>
      </div>

      <div class="botoes">
        <button onclick="verificar()">Verificar respostas</button>
        <button class="secundario" onclick="recomecar()">Recomeçar</button>
      </div>

      <div class="feedback" id="feedback"></div>

      <script>
        const ZONAS = ["PENDENTES", "VALIDAR", "REDIRECIONAR", "CONSEQUENCIA"];
        const NOMES_ZONA = {
          "VALIDAR": "Validar",
          "REDIRECIONAR": "Redirecionar comportamento",
          "CONSEQUENCIA": "Consequência lógica"
        };

        const SITUACOES = [
          [
            "Não querer desligar a televisão",
            "VALIDAR",
            "Acolher a frustração e manter um limite claro (ex.: «É difícil parar quando estás a gostar; desligamos agora e lemos um livro»).",
            "Alternativa útil: redirecionar para a transição seguinte se houver resistência."
          ],
          [
            "Crise emocional depois da escola",
            "VALIDAR",
            "Oferecer descanso, presença e apoio emocional sem apressar a descarga.",
            "Alternativa útil: redirecionar para um espaço calmo, água ou colo."
          ],
          [
            "Resistir à cadeira do carro",
            "CONSEQUENCIA",
            "A resistência pode ser acolhida, mas nunca iniciar a viagem sem o cinto bem colocado (a viagem só arranca em segurança).",
            "Alternativa útil: validar o desconforto sem negociar a regra de segurança."
          ],
          [
            "Birras",
            "VALIDAR",
            "A emoção não precisa de ser interrompida; garantir segurança e acompanhar.",
            "Alternativa útil: redirecionar apenas se houver risco físico."
          ],
          [
            "Discussões por brinquedos",
            "VALIDAR",
            "Dar espaço para negociar, intervindo se houver agressão.",
            "Alternativa útil: redirecionar para uma troca ou pausa temporária do objeto."
          ],
          [
            "Atirar um brinquedo",
            "REDIRECIONAR",
            "Intervir se houver risco e ensinar formas seguras de expressar frustração (ex.: bater numa almofada).",
            "Consequência lógica associada: o brinquedo pousa até haver cuidado."
          ],
          [
            "Fugir a correr",
            "CONSEQUENCIA",
            "Intervir imediatamente se existir perigo; consequência lógica: voltar à mão ou ao carrinho até ao local seguro.",
            "Alternativa útil: redirecionar para um espaço fechado onde possa correr."
          ],
          [
            "Bater num irmão",
            "REDIRECIONAR",
            "Parar a agressão e proteger as crianças, oferecendo uma forma segura de dizer «chega» ou afastar-se.",
            "Consequência lógica associada: reparação simples quando ambos estiverem calmos."
          ],
          [
            "Não arrumar",
            "CONSEQUENCIA",
            "Orientar a responsabilidade sem transformar numa emergência; consequência lógica: a próxima atividade só começa depois de arrumar o essencial.",
            "Alternativa útil: redirecionar para um pedido pequeno e concreto."
          ],
          [
            "Gritar em público",
            "REDIRECIONAR",
            "Ajudar a regular e definir limites conforme o contexto, sem presumir perigo (ex.: baixar o tom ou ir para fora).",
            "Alternativa útil: validar a vontade de ser ouvido."
          ]
        ];

        let posicoes = {};
        let selecionado = null;
        let dragId = null;

        function render() {
          ZONAS.forEach(z => {
            document.getElementById("zona-" + z).innerHTML = "";
          });

          SITUACOES.forEach(([texto], idx) => {
            const z = posicoes[idx] || "PENDENTES";
            const el = document.createElement("div");
            el.className = "cartao" + (selecionado === idx ? " selecionado" : "");
            el.textContent = texto;
            el.draggable = true;

            el.addEventListener("dragstart", (e) => {
              dragId = idx;
              e.dataTransfer.setData("text/plain", idx);
            });

            el.addEventListener("click", (e) => {
              e.stopPropagation();
              selecionado = (selecionado === idx) ? null : idx;
              render();
            });

            document.getElementById("zona-" + z).appendChild(el);
          });

          const total = Object.values(posicoes).filter(v => v !== "PENDENTES").length;
          document.getElementById("progresso").textContent = `${total} de ${SITUACOES.length} situações colocadas`;
        }

        document.querySelectorAll(".zona").forEach(zonaEl => {
          const nome = zonaEl.getAttribute("data-zona");

          zonaEl.addEventListener("dragover", (e) => {
            e.preventDefault();
            zonaEl.classList.add("drag-over");
          });

          zonaEl.addEventListener("dragleave", () => {
            zonaEl.classList.remove("drag-over");
          });

          zonaEl.addEventListener("drop", (e) => {
            e.preventDefault();
            zonaEl.classList.remove("drag-over");
            const idx = dragId !== null ? dragId : Number(e.dataTransfer.getData("text/plain"));
            if (!Number.isNaN(idx)) {
              posicoes[idx] = nome;
              dragId = null;
              selecionado = null;
              render();
            }
          });

          zonaEl.addEventListener("click", () => {
            if (selecionado !== null) {
              posicoes[selecionado] = nome;
              selecionado = null;
              render();
            }
          });
        });

        function verificar() {
          const fb = document.getElementById("feedback");
          const faltam = SITUACOES.some((_, i) => !posicoes[i] || posicoes[i] === "PENDENTES");
          if (faltam) {
            fb.style.display = "block";
            fb.innerHTML = "<span class='erro'>Ainda faltam cartões.</span> Coloca as 10 situações numa das 3 hipóteses antes de verificar.";
            return;
          }

          let pontos = 0;
          const linhas = SITUACOES.map(([texto, certo, exp, alt], i) => {
            const escolha = posicoes[i];
            const acertou = escolha === certo;
            if (acertou) pontos++;
            const classe = acertou ? "ok" : "erro";
            const simbolo =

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
