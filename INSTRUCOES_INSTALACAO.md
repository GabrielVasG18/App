# 🚀 Instruções para Fazer o Site Funcionar

## 📋 Pré-requisitos

1. **MySQL instalado** no seu computador
2. **Python 3.12** (já está instalado)
3. **Node.js** (para o frontend)

## 🔧 Passos para Configuração

### 1. Banco de Dados MySQL (Já Configurado!)

✅ **Seu banco de dados já está configurado no servidor:**
- **Host**: srv1548.hstgr.io
- **Banco**: u519293672_app
- **Usuário**: u519293672_gabrielvasg
- **Senha**: Gdvg@2025

**Não precisa criar nada!** O banco já está pronto para uso.

### 2. Configurar o Backend

1. **Copie o arquivo de configuração:**
   ```bash
   cd backend
   copy env_example.txt .env
   ```

2. **O arquivo `.env` já está configurado** com suas credenciais do banco:
   - `DB_HOST`: srv1548.hstgr.io
   - `DB_NAME`: u519293672_app
   - `DB_USER`: u519293672_gabrielvasg
   - `DB_PASSWORD`: Gdvg@2025

3. **Instale as dependências:**
   ```bash
   .\venv\Scripts\activate
   pip install -r requirements.txt
   ```

4. **Execute o backend:**
   ```bash
   python app/main.py
   ```

### 3. Configurar o Frontend

1. **Copie o arquivo de configuração:**
   ```bash
   cd frontend
   copy env_example.txt .env
   ```

2. **Instale as dependências:**
   ```bash
   npm install
   ```

3. **Execute o frontend:**
   ```bash
   npm run dev
   ```

## 🌐 Acessar o Site

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **Documentação da API**: http://localhost:8000/docs

## 🔍 Verificar se Está Funcionando

1. Acesse http://localhost:8000/health - deve retornar status "healthy"
2. Acesse http://localhost:5173 - deve abrir a página de login
3. Teste criar uma conta e fazer login

## ❗ Problemas Comuns

### Erro de conexão com MySQL:
- Verifique sua conexão com a internet
- Confirme as credenciais no arquivo `.env`
- Teste a conexão: `mysql -h srv1548.hstgr.io -u u519293672_gabrielvasg -p`

### Erro no frontend:
- Verifique se o backend está rodando na porta 8000
- Confirme a URL no arquivo `.env` do frontend

### Erro de dependências:
- Reinstale as dependências: `pip install -r requirements.txt`
- Para o frontend: `npm install`

## 📞 Precisa de Ajuda?

Se encontrar algum problema, verifique:
1. Se o MySQL está rodando
2. Se as portas 8000 e 5173 estão livres
3. Se os arquivos `.env` foram criados corretamente
4. Se todas as dependências foram instaladas
