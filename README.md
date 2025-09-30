# Sistema de Comparação de Planilhas

![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=Streamlit&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)

Uma aplicação web desenvolvida em Streamlit para comparação e enriquecimento de planilhas usando CPF ou Nº SEI Projeto como chaves de correspondência.

## ✨ Funcionalidades

- **🔐 Sistema de Login** - Acesso seguro às funcionalidades
- **📊 Duas Modalidades de Comparação**:
  - **CPF**: Para dados pessoais e individuais
  - **Nº SEI Projeto**: Para dados de projetos institucionais
- **💰 Formatação Monetária Automática** - Valores formatados como R$ 770,00
- **📁 Suporte a Múltiplos Formatos** - Excel (.xlsx, .xls) e CSV
- **🎯 Detecção Inteligente de Colunas** - Reconhece variações de nomes de colunas
- **📥 Download Automático** - Resultados exportados em Excel formatado

## 🚀 Instalação Rápida

### Pré-requisitos
- Python 3.8 ou superior
- pip (gerenciador de pacotes do Python)

### 1. Clone ou baixe os arquivos do projeto

### 2. Crie um ambiente virtual (recomendado)
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 3. Instale as dependências
```bash
pip install -r requirements.txt
```

### 4. Execute a aplicação
```bash
streamlit run app.py
```

### 5. Acesse no navegador
```
http://localhost:8501
```

## 🔧 Dependências

O arquivo `requirements.txt` contém:

```txt
streamlit>=1.28.0
pandas>=1.5.0
openpyxl>=3.1.0
xlrd>=2.0.1
```

## 📋 Como Usar

### 🔐 Login
- **Usuário**: `admin`
- **Senha**: `admin123`

### 📊 Comparador por CPF
**Planilha 1 (Origem)**: Base completa com dados dos indivíduos
**Planilha 2 (Destino)**: Planilha a ser enriquecida

**Colunas copiadas** (quando encontradas):
- Data de Nascimento
- UF
- Instituição de Ensino  
- CNPJ da Instituição de Ensino
- Valor da Bolsa (formatado automaticamente)

### 📋 Comparador por SEI
**Planilha 1**: Base dos projetos
**Planilha 2**: Participantes dos projetos

**Colunas copiadas**:
- UF
- CNPJ da Instituição de Ensino
- Instituição de Ensino
- Valor da Bolsa (formatado automaticamente)

## 🎯 Funcionalidades Avançadas

### Detecção Inteligente de Colunas
O sistema reconhece variações de nomes como:
- `CPF`, `cpf`, `Cpf`
- `Nº SEI Projeto`, `n sei projeto`, `numero sei`
- `Data de Nascimento`, `data nascimento`, `nascimento`
- `Valor da Bolsa`, `valor bolsa`, `bolsa`

### Formatação Monetária Automática
Conversões automáticas para `R$ 770,00`:
- `770` → `R$ 770,00`
- `770.00` → `R$ 770,00` 
- `770,00` → `R$ 770,00`
- `R$ 770` → `R$ 770,00`

### Codificação Flexível
- Suporte a UTF-8 e Latin-1
- Compatível com Excel e CSV
- Preserva acentuação

## 🐛 Solução de Problemas

### Erro ao ler arquivos .xls
```bash
pip install xlrd==1.2.0
```

### Problemas de codificação
- O sistema tenta primeiro UTF-8, depois Latin-1
- Verifique se o arquivo está salvo com codificação compatível

### Colunas não encontradas
- Verifique os nomes das colunas nas planilhas
- O sistema é case-insensitive e ignora acentos

## 📁 Estrutura do Projeto

```
sistema-planilhas/
├── app.py                 # Aplicação principal
├── requirements.txt       # Dependências
├── README.md             # Este arquivo
└── venv/                 # Ambiente virtual (criado)
```

## 🔒 Segurança

- Sistema de autenticação básico
- Session state para controle de acesso
- Credenciais configuráveis

## 📞 Suporte

Em caso de problemas:
1. Verifique se todas as dependências estão instaladas
2. Confirme que as planilhas possuem as colunas necessárias
3. Teste com arquivos de exemplo menores

## 📄 Licença

Este projeto é para uso interno.

---

**Desenvolvido com ❤️ usando Streamlit e Python**