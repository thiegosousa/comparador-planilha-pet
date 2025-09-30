# -*- coding: utf-8 -*-
"""
Sistema Integrado de Comparação de Planilhas
Página única com login e seleção de funcionalidades
"""

import streamlit as st
import pandas as pd
import io
import unicodedata
import re
from datetime import datetime
import hashlib

# Configuração da página
st.set_page_config(
    page_title="Sistema de Comparação de Planilhas",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------- Configurações de Segurança ----------
def make_hashes(password):
    return hashlib.sha256(str.encode(password)).hexdigest()

def check_hashes(password, hashed_text):
    return make_hashes(password) == hashed_text

# ---------- Helpers Comuns ----------
def remove_accents(text: str) -> str:
    if not isinstance(text, str):
        return text
    nfkd = unicodedata.normalize('NFKD', text)
    return ''.join([c for c in nfkd if not unicodedata.combining(c)])

def normalize_col_name(name: str) -> str:
    if not isinstance(name, str):
        return ''
    name = name.strip().lower()
    name = remove_accents(name)
    name = re.sub(r'[^a-z0-9\s]', '', name)
    return name

def read_table(uploaded_file):
    """Lê Excel (.xlsx, .xls) ou CSV, cuidando de encoding"""
    fname = uploaded_file.name.lower()
    try:
        if fname.endswith('.xlsx'):
            df = pd.read_excel(uploaded_file, engine='openpyxl', dtype=str)
        elif fname.endswith('.xls'):
            try:
                df = pd.read_excel(uploaded_file, engine='xlrd', dtype=str)
            except ImportError:
                raise ImportError("Para abrir arquivos .xls instale: pip install xlrd==1.2.0")
        else:
            try:
                df = pd.read_csv(uploaded_file, dtype=str, encoding='utf-8-sig')
            except Exception:
                uploaded_file.seek(0)
                df = pd.read_csv(uploaded_file, dtype=str, encoding='latin1')
    except Exception as e:
        st.error(f"Erro lendo o arquivo {uploaded_file.name}: {e}")
        return None
    return df

def find_column_by_variants(cols, variants):
    """Busca coluna em cols pela lista de variantes."""
    norm_map = {normalize_col_name(c): c for c in cols}
    for v in variants:
        key = normalize_col_name(v)
        if key in norm_map:
            return norm_map[key]
    return None

def digits_only(s):
    if pd.isna(s):
        return ''
    return re.sub(r'\D', '', str(s))

def format_currency(value):
    """
    Formata valores para o padrão monetário brasileiro R$ 770,00
    """
    if pd.isna(value) or value == '' or value is None:
        return ''
    
    try:
        # Remove qualquer formatação existente e converte para float
        value_str = str(value).strip()
        
        # Remove R$, pontos, espaços e converte vírgula para ponto
        value_clean = re.sub(r'[^\d,]', '', value_str)
        value_clean = value_clean.replace(',', '.')
        
        # Converte para float
        try:
            value_float = float(value_clean)
        except:
            # Se não conseguir converter, tenta remover decimais extras
            parts = value_clean.split('.')
            if len(parts) > 1:
                value_clean = parts[0] + '.' + ''.join(parts[1:])
                value_float = float(value_clean)
            else:
                value_float = float(value_clean)
        
        # Formata no padrão brasileiro: R$ 770,00
        formatted = f"R$ {value_float:,.2f}"
        formatted = formatted.replace(',', 'X').replace('.', ',').replace('X', '.')
        
        return formatted
    except Exception as e:
        # Se der erro, retorna o valor original
        return str(value)

def format_date(value):
    """
    Formata datas para o padrão DD/MM/YYYY (27/10/1983)
    """
    if pd.isna(value) or value == '' or value is None:
        return ''
    
    try:
        # Tenta converter para datetime
        date_obj = pd.to_datetime(value, errors='coerce', dayfirst=True)
        if pd.isna(date_obj):
            return str(value)
        
        # Formata no padrão DD/MM/YYYY
        return date_obj.strftime('%d/%m/%Y')
    except Exception as e:
        # Se der erro, retorna o valor original
        return str(value)

# ---------- Página de Login ----------
def login_page():
    """Página de autenticação do usuário"""
    
    # CSS para estilização
    st.markdown("""
        <style>
        .main {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        }
        .login-container {
            background: white;
            padding: 2rem;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            margin: 2rem auto;
            max-width: 400px;
        }
        .stButton>button {
            width: 100%;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 0.5rem 1rem;
            border-radius: 5px;
        }
        </style>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1,2,1])
    with col2:
        st.markdown('<div class="login-container">', unsafe_allow_html=True)
        
        st.markdown("""
            <div style='text-align: center; margin-bottom: 2rem;'>
                <h1 style='color: #333; margin-bottom: 0.5rem;'>🔐</h1>
                <h2 style='color: #333;'>Sistema de Planilhas</h2>
                <p style='color: #666;'>Faça login para acessar as ferramentas</p>
            </div>
        """, unsafe_allow_html=True)
        
        with st.form("login_form"):
            username = st.text_input("👤 Usuário", placeholder="Digite seu usuário")
            password = st.text_input("🔒 Senha", type="password", placeholder="Digite sua senha")
            submit = st.form_submit_button("Entrar")
            
            if submit:
                # Credenciais padrão (em produção, usar banco de dados)
                if username == "admin" and password == "admin123":
                    st.session_state.logged_in = True
                    st.session_state.username = username
                    st.rerun()
                else:
                    st.error("❌ Usuário ou senha incorretos")
        
        st.markdown("""
            <div style='text-align: center; margin-top: 2rem; color: #666; font-size: 0.8rem;'>
                <p><strong>Credenciais de demonstração:</strong></p>
                <p>Usuário: admin | Senha: admin123</p>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)

# ---------- Página Principal com Seleção ----------
def main_page():
    """Página principal com seleção de funcionalidades"""
    
    # Sidebar com navegação e informações
    with st.sidebar:
        st.markdown(f"""
            <div style='text-align: center; padding: 1rem; background: #f0f2f6; border-radius: 10px; margin-bottom: 1rem;'>
                <h3>👋 Olá, {st.session_state.username}!</h3>
                <p style='font-size: 0.8rem; color: #666;'>Sistema de Comparação de Planilhas</p>
            </div>
        """, unsafe_allow_html=True)
        
        if st.button("🚪 Sair", use_container_width=True):
            st.session_state.logged_in = False
            st.rerun()
        
        st.markdown("---")
        st.markdown("### 📋 Navegação")
        
        # Seleção de funcionalidade
        app_selection = st.radio(
            "Selecione a funcionalidade:",
            ["Comparador por CPF", "Comparador por SEI"],
            index=0
        )
        
        st.markdown("---")
        st.markdown("### ℹ️ Sobre")
        st.markdown("""
        - **CPF**: Para dados pessoais
        - **SEI**: Para dados de projetos
        - Suporte a Excel e CSV
        - Codificação UTF-8
        - **Valor da Bolsa**: Formatado como R$ 770,00
        - **Data de Nascimento**: Formatada como 27/10/1983
        """)
    
    # Conteúdo principal baseado na seleção
    st.markdown(f"# 📊 {app_selection}")
    
    if app_selection == "Comparador por CPF":
        cpf_comparator()
    else:
        sei_comparator()

# ---------- Comparador por CPF ----------
def cpf_comparator():
    """Funcionalidade de comparação por CPF"""
    
    st.markdown("""
    **Instruções:** 
    - Planilha 1: Contém dados completos com CPF
    - Planilha 2: Receberá os dados complementares
    - A correspondência é feita pelo campo CPF
    - **Valor da Bolsa** será formatado como R$ 770,00
    - **Data de Nascimento** será formatada como 27/10/1983
    """)
    
    with st.sidebar:
        st.markdown("### ⚙️ Configurações CPF")
        filler_cpf = st.text_input("Valor para não encontrados (CPF)", value="NÃO", key="filler_cpf")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📁 Planilha 1 (Origem)")
        f1_cpf = st.file_uploader("Upload da base completa", 
                                type=['xlsx','xls','csv','txt'], 
                                key="p1_cpf")
        
    with col2:
        st.subheader("📁 Planilha 2 (Destino)")
        f2_cpf = st.file_uploader("Upload da planilha a ser complementada", 
                                type=['xlsx','xls','csv','txt'], 
                                key="p2_cpf")
    
    if st.button("🔄 Processar com CPF", type="primary", use_container_width=True):
        if not f1_cpf or not f2_cpf:
            st.warning("⚠️ Envie as duas planilhas antes de processar.")
        else:
            process_cpf_comparison(f1_cpf, f2_cpf, filler_cpf)

# ---------- Comparador por SEI ----------
def sei_comparator():
    """Funcionalidade de comparação por SEI"""
    
    st.markdown("""
    **Instruções:** 
    - Planilha 1: Base completa dos projetos
    - Planilha 2: Participantes dos projetos
    - A correspondência é feita pelo campo Nº SEI Projeto
    - **Valor da Bolsa** será formatado como R$ 770,00
    - **Data de Nascimento** será formatada como 27/10/1983
    """)
    
    with st.sidebar:
        st.markdown("### ⚙️ Configurações SEI")
        filler_sei = st.text_input("Valor para não encontrados (SEI)", value="NÃO", key="filler_sei")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📁 Planilha 1 (Base dos projetos)")
        f1_sei = st.file_uploader("Upload da base de projetos", 
                                type=['xlsx','xls','csv','txt'], 
                                key="p1_sei")
        
    with col2:
        st.subheader("📁 Planilha 2 (Participantes)")
        f2_sei = st.file_uploader("Upload dos participantes", 
                                type=['xlsx','xls','csv','txt'], 
                                key="p2_sei")
    
    if st.button("🔄 Processar com SEI", type="primary", use_container_width=True):
        if not f1_sei or not f2_sei:
            st.warning("⚠️ Envie as duas planilhas antes de processar.")
        else:
            process_sei_comparison(f1_sei, f2_sei, filler_sei)

# ---------- Lógica do Processamento CPF ----------
def process_cpf_comparison(f1, f2, filler_when_not_found):
    """Processa a comparação por CPF"""
    
    with st.spinner("📖 Lendo arquivos..."):
        df1 = read_table(f1)
        df2 = read_table(f2)
        if df1 is None or df2 is None:
            return

    # Verificar se a coluna CPF existe
    if "CPF" not in df1.columns or "CPF" not in df2.columns:
        missing = []
        if "CPF" not in df1.columns:
            missing.append("Planilha 1")
        if "CPF" not in df2.columns:
            missing.append("Planilha 2")
        st.error(f"❌ Coluna 'CPF' não encontrada em: {', '.join(missing)}")
        return

    # Detectar colunas na Planilha 1
    cols1 = list(df1.columns)
    dob_variants = ['data de nascimento', 'data nascimento', 'nascimento']
    uf_variants = ['uf', 'estado']
    instituicao_variants = ['instituicao de ensino', 'instituicao', 'instituição de ensino']
    cnpj_variants = ['cnpj', 'cnpj da instituicao de ensino', 'cnpj instituicao']
    valor_bolsa_variants = ['valor da bolsa', 'valor bolsa', 'bolsa', 'valor']

    dob_col_1 = find_column_by_variants(cols1, dob_variants)
    uf_col_1 = find_column_by_variants(cols1, uf_variants)
    instituicao_col_1 = find_column_by_variants(cols1, instituicao_variants)
    cnpj_col_1 = find_column_by_variants(cols1, cnpj_variants)
    valor_bolsa_col_1 = find_column_by_variants(cols1, valor_bolsa_variants)

    # Criar lookup da Planilha 1
    with st.spinner("🔍 Criando índice por CPF..."):
        df1['_cpf_norm'] = df1['CPF'].apply(digits_only)
        lookup = {}
        for _, row in df1.iterrows():
            key = row.get('_cpf_norm', '')
            if not key:
                continue
            
            # Formatar Valor da Bolsa se existir
            valor_bolsa_value = row.get(valor_bolsa_col_1, '') if valor_bolsa_col_1 else ''
            if valor_bolsa_value and valor_bolsa_value != filler_when_not_found:
                valor_bolsa_value = format_currency(valor_bolsa_value)
            
            # Formatar Data de Nascimento se existir
            dob_value = row.get(dob_col_1, '') if dob_col_1 else ''
            if dob_value and dob_value != filler_when_not_found:
                dob_value = format_date(dob_value)
            
            lookup[key] = {
                'dob': dob_value,
                'uf': row.get(uf_col_1, '') if uf_col_1 else '',
                'instituicao': row.get(instituicao_col_1, '') if instituicao_col_1 else '',
                'cnpj': row.get(cnpj_col_1, '') if cnpj_col_1 else '',
                'valor_bolsa': valor_bolsa_value
            }

    # Preencher Planilha 2
    with st.spinner("🔄 Preenchendo dados..."):
        df2['_cpf_norm'] = df2['CPF'].apply(digits_only)
        matches = 0
        no_matches = 0
        
        for i, row in df2.iterrows():
            key = row.get('_cpf_norm', '')
            if key and key in lookup:
                if dob_col_1:
                    df2.at[i, dob_col_1] = lookup[key].get('dob', '') or filler_when_not_found
                if uf_col_1:
                    df2.at[i, uf_col_1] = lookup[key].get('uf', '') or filler_when_not_found
                if instituicao_col_1:
                    df2.at[i, instituicao_col_1] = lookup[key].get('instituicao', '') or filler_when_not_found
                if cnpj_col_1:
                    df2.at[i, cnpj_col_1] = lookup[key].get('cnpj', '') or filler_when_not_found
                if valor_bolsa_col_1:
                    df2.at[i, valor_bolsa_col_1] = lookup[key].get('valor_bolsa', '') or filler_when_not_found
                matches += 1
            else:
                if dob_col_1:
                    df2.at[i, dob_col_1] = filler_when_not_found
                if uf_col_1:
                    df2.at[i, uf_col_1] = filler_when_not_found
                if instituicao_col_1:
                    df2.at[i, instituicao_col_1] = filler_when_not_found
                if cnpj_col_1:
                    df2.at[i, cnpj_col_1] = filler_when_not_found
                if valor_bolsa_col_1:
                    df2.at[i, valor_bolsa_col_1] = filler_when_not_found
                no_matches += 1

        df2.drop(columns=['_cpf_norm'], inplace=True)
        if '_cpf_norm' in df1.columns:
            df1.drop(columns=['_cpf_norm'], inplace=True)

    # Resultados
    st.success("✅ Processamento concluído!")
    st.info(f"**Resultados:** {matches} correspondências, {no_matches} não encontrados")
    
    # Visualização e download
    show_results_and_download(df2, "CPF")

# ---------- Lógica do Processamento SEI ----------
def process_sei_comparison(f1, f2, filler_when_not_found):
    """Processa a comparação por SEI"""
    
    with st.spinner("📖 Lendo arquivos..."):
        df1 = read_table(f1)
        df2 = read_table(f2)
        if df1 is None or df2 is None:
            return

    cols1 = list(df1.columns)
    cols2 = list(df2.columns)

    # Encontrar coluna Nº SEI Projeto
    sei_variants = ['nº sei projeto', 'n sei projeto', 'numero sei projeto', 'num sei projeto', 'n sei', 'sei projeto']
    
    sei_col_1 = find_column_by_variants(cols1, sei_variants)
    sei_col_2 = find_column_by_variants(cols2, sei_variants)

    if not sei_col_1:
        st.error(f"❌ Coluna 'Nº SEI Projeto' não encontrada na Planilha 1")
        return
        
    if not sei_col_2:
        st.error(f"❌ Coluna 'Nº SEI Projeto' não encontrada na Planilha 2")
        return

    # Detectar colunas para copiar
    uf_variants = ['uf', 'estado']
    instituicao_variants = ['instituicao de ensino', 'instituicao', 'instituição de ensino']
    cnpj_variants = ['cnpj', 'cnpj da instituicao de ensino', 'cnpj instituicao']
    valor_bolsa_variants = ['valor da bolsa', 'valor bolsa', 'bolsa', 'valor']
    dob_variants = ['data de nascimento', 'data nascimento', 'nascimento']

    uf_col_1 = find_column_by_variants(cols1, uf_variants)
    instituicao_col_1 = find_column_by_variants(cols1, instituicao_variants)
    cnpj_col_1 = find_column_by_variants(cols1, cnpj_variants)
    valor_bolsa_col_1 = find_column_by_variants(cols1, valor_bolsa_variants)
    dob_col_1 = find_column_by_variants(cols1, dob_variants)

    # Verificar colunas necessárias
    missing_cols = []
    if not uf_col_1:
        missing_cols.append("UF")
    if not instituicao_col_1:
        missing_cols.append("Instituição de Ensino")
    if not cnpj_col_1:
        missing_cols.append("CNPJ da Instituição de Ensino")
        
    if missing_cols:
        st.error(f"❌ Colunas não encontradas na Planilha 1: {', '.join(missing_cols)}")
        return

    # Encontrar Data de Nascimento na Planilha 2
    dob_col_2 = find_column_by_variants(cols2, dob_variants)
    
    if not dob_col_2:
        st.error(f"❌ Coluna 'Data de Nascimento' não encontrada na Planilha 2")
        return

    # Criar lookup
    with st.spinner("🔍 Criando índice por SEI..."):
        lookup = {}
        for _, row in df1.iterrows():
            key = row.get(sei_col_1, '')
            if not key or pd.isna(key):
                continue
            key = str(key).strip()
            
            # Formatar Valor da Bolsa se existir
            valor_bolsa_value = row.get(valor_bolsa_col_1, '') if valor_bolsa_col_1 else ''
            if valor_bolsa_value and valor_bolsa_value != filler_when_not_found:
                valor_bolsa_value = format_currency(valor_bolsa_value)
            
            # Formatar Data de Nascimento se existir
            dob_value = row.get(dob_col_1, '') if dob_col_1 else ''
            if dob_value and dob_value != filler_when_not_found:
                dob_value = format_date(dob_value)
            
            lookup[key] = {
                'uf': row.get(uf_col_1, ''),
                'instituicao': row.get(instituicao_col_1, ''),
                'cnpj': row.get(cnpj_col_1, ''),
                'valor_bolsa': valor_bolsa_value,
                'dob': dob_value
            }

    # Adicionar colunas na Planilha 2 após Data de Nascimento
    additional_cols = []
    if uf_col_1:
        additional_cols.append(uf_col_1)
    if instituicao_col_1:
        additional_cols.append(instituicao_col_1)
    if cnpj_col_1:
        additional_cols.append(cnpj_col_1)
    if valor_bolsa_col_1:
        additional_cols.append(valor_bolsa_col_1)

    for c in additional_cols:
        if c not in df2.columns:
            df2[c] = ''

    # Reorganizar colunas - inserir após Data de Nascimento
    dob_idx = cols2.index(dob_col_2)
    new_cols = cols2[:dob_idx + 1] + additional_cols + cols2[dob_idx + 1:]
    df2 = df2.reindex(columns=new_cols)

    # Preencher Planilha 2
    with st.spinner("🔄 Preenchendo dados..."):
        matches = 0
        no_matches = 0
        
        for i, row in df2.iterrows():
            key = str(row.get(sei_col_2, '')).strip()
            if key and key in lookup:
                df2.at[i, uf_col_1] = lookup[key].get('uf', '') or filler_when_not_found
                df2.at[i, instituicao_col_1] = lookup[key].get('instituicao', '') or filler_when_not_found
                df2.at[i, cnpj_col_1] = lookup[key].get('cnpj', '') or filler_when_not_found
                if valor_bolsa_col_1:
                    df2.at[i, valor_bolsa_col_1] = lookup[key].get('valor_bolsa', '') or filler_when_not_found
                matches += 1
            else:
                df2.at[i, uf_col_1] = filler_when_not_found
                df2.at[i, instituicao_col_1] = filler_when_not_found
                df2.at[i, cnpj_col_1] = filler_when_not_found
                if valor_bolsa_col_1:
                    df2.at[i, valor_bolsa_col_1] = filler_when_not_found
                no_matches += 1

    st.success("✅ Processamento concluído!")
    st.info(f"**Resultados:** {matches} correspondências, {no_matches} não encontrados")
    
    show_results_and_download(df2, "SEI")

# ---------- Visualização e Download ----------
def show_results_and_download(df, comparator_type):
    """Exibe resultados e opção de download"""
    
    st.subheader("📋 Pré-visualização dos Resultados")
    
    # Aplicar formatação monetária e de data na visualização
    display_df = df.copy()
    valor_bolsa_variants = ['valor da bolsa', 'valor bolsa', 'bolsa', 'valor']
    dob_variants = ['data de nascimento', 'data nascimento', 'nascimento']
    
    for col in display_df.columns:
        col_normalized = normalize_col_name(col)
        
        # Formatar Valor da Bolsa
        for variant in valor_bolsa_variants:
            if col_normalized == normalize_col_name(variant):
                display_df[col] = display_df[col].apply(lambda x: format_currency(x) if x and x != 'NÃO' else x)
                break
        
        # Formatar Data de Nascimento
        for variant in dob_variants:
            if col_normalized == normalize_col_name(variant):
                display_df[col] = display_df[col].apply(lambda x: format_date(x) if x and x != 'NÃO' else x)
                break
    
    st.dataframe(display_df.head(100), use_container_width=True)
    
    # Download
    hoje = datetime.today()
    mes_ano = hoje.strftime("%B_%Y")
    
    with st.spinner("💾 Gerando arquivo..."):
        towrite = io.BytesIO()
        try:
            # Aplicar formatação monetária e de data também no arquivo de download
            download_df = df.copy()
            for col in download_df.columns:
                col_normalized = normalize_col_name(col)
                
                # Formatar Valor da Bolsa
                for variant in valor_bolsa_variants:
                    if col_normalized == normalize_col_name(variant):
                        download_df[col] = download_df[col].apply(lambda x: format_currency(x) if x and x != 'NÃO' else x)
                        break
                
                # Formatar Data de Nascimento
                for variant in dob_variants:
                    if col_normalized == normalize_col_name(variant):
                        download_df[col] = download_df[col].apply(lambda x: format_date(x) if x and x != 'NÃO' else x)
                        break
            
            with pd.ExcelWriter(towrite, engine='openpyxl') as writer:
                download_df.to_excel(writer, index=False, sheet_name='Resultado')
            towrite.seek(0)
            b64_content = towrite.read()
            
            filename = f"Resultado_{comparator_type}_{mes_ano}.xlsx"
            
            st.download_button(
                label="📥 Download do Resultado (.xlsx)",
                data=b64_content,
                file_name=filename,
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )
        except Exception as e:
            st.error(f"❌ Erro ao gerar o arquivo Excel: {e}")

# ---------- Aplicação Principal ----------
def main():
    """Função principal da aplicação"""
    
    # Inicializar session state
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    if 'username' not in st.session_state:
        st.session_state.username = ""
    
    # Verificar autenticação
    if not st.session_state.logged_in:
        login_page()
    else:
        main_page()

if __name__ == "__main__":
    main()