import hashlib
import streamlit as st

SENHA_ADMIN_BACKOFFICE = "admin-ninho-2026"
CLIENTES_BLOQUEADOS_INICIAIS = set()  # ex.: {"exemplo@familia.pt"}


@st.cache_resource
def obter_gestao_acessos() -> dict:
    """Guarda clientes bloqueados e registo de entradas em memória do servidor."""
    return {
        "bloqueados": set(CLIENTES_BLOQUEADOS_INICIAIS),
        "entradas": [],
    }


def normalizar_id_cliente(identificador: str) -> str:
    return identificador.strip().lower()


def cliente_esta_bloqueado(identificador: str) -> bool:
    gestao = obter_gestao_acessos()
    return normalizar_id_cliente(identificador) in gestao["bloqueados"]


# --- NO ECRÃ DE ENTRADA (APÓS VALIDAR A PALAVRA-PASSE DO GRUPO) ---
id_cliente = st.text_input(
    "E-mail ou código da sua família",
    placeholder="Ex: familia.silva@exemplo.com",
)
# Ao clicar em "Entrar no Ninho":
# id_limpo = normalizar_id_cliente(id_cliente)
# st.session_state.cliente_id = id_limpo
# gestao = obter_gestao_acessos()
# if id_limpo and id_limpo not in gestao["entradas"]:
#     gestao["entradas"].append(id_limpo)


# --- BLOQUEIO DE CONTEÚDOS QUANDO O CLIENTE ESTÁ NA LISTA ---
cliente_atual = st.session_state.get("cliente_id", "")
if cliente_atual and cliente_esta_bloqueado(cliente_atual):
    st.error("Acesso temporariamente suspenso por regularização pendente.")
    st.info(
        "A sua palavra-passe geral mantém-se igual. Assim que o pagamento for "
        "confirmado, o acesso é reativado sem necessidade de alterar chaves. "
        "Contacto: remediodefamilia@gmail.com"
    )
    st.stop()


# --- MINI-BACKOFFICE NA BARRA LATERAL ---
with st.sidebar:
    st.divider()
    st.markdown("### 🔐 Backoffice (Facilitadora)")
    senha_admin = st.text_input(
        "Chave de administração",
        type="password",
        key="admin_senha_input",
    )
    if senha_admin == SENHA_ADMIN_BACKOFFICE:
        gestao = obter_gestao_acessos()

        with st.form("form_bloquear_cliente", clear_on_submit=True):
            alvo_bloquear = st.text_input(
                "E-mail ou código a bloquear",
                placeholder="cliente@exemplo.com",
            )
            if st.form_submit_button("Bloquear acesso", use_container_width=True):
                limpo = normalizar_id_cliente(alvo_bloquear)
                if limpo:
                    gestao["bloqueados"].add(limpo)
                    st.success(f"Acesso bloqueado para: {limpo}")
                    st.rerun()

        if gestao["bloqueados"]:
            st.markdown("**Clientes bloqueados:**")
            for cli in sorted(gestao["bloqueados"]):
                col_a, col_b = st.columns([2.2, 1])
                col_a.write(cli)
                if col_b.button("Libertar", key=f"lib_{hashlib.md5(cli.encode()).hexdigest()}"):
                    gestao["bloqueados"].remove(cli)
                    st.rerun()
        else:
            st.caption("Nenhum cliente bloqueado de momento.")

        if gestao["entradas"]:
            st.markdown("**Entradas registadas (sessão atual):**")
            for ent in reversed(gestao["entradas"][-10:]):
                estado = "🔒 Bloqueado" if ent in gestao["bloqueados"] else "🟢 Ativo"
                st.caption(f"{ent} — {estado}")
