# 🔐 Sistema de Autenticação Django — Login, Cadastro, 2FA e Recuperação de Senha

Este projeto implementa um sistema de autenticação completo em **Django**, com três funcionalidades principais:

1. ✅ **Validação de formulários de cadastro e login no backend**
2. 🔑 **Autenticação em duas etapas (2FA) com código temporário via e-mail**
3. 📩 **Recuperação de senha com envio de link por e-mail**

---

## 🚀 Pré-requisitos

Antes de iniciar, certifique-se de ter instalado:

- Python 3.12+
- Django 5.x
- PyOTP (para gerar códigos 2FA)
- Configuração de SMTP (Gmail)

Para instalar as dependências:
```bash
pip install django pyotp
```

---

## ⚙️ Configuração inicial

1. **Ative o ambiente virtual (caso ainda não esteja ativo):**
```bash
.\.venv\Scriptsctivate
```

2. **Execute as migrações:**
```bash
python manage.py migrate
```

3. **Inicie o servidor:**
```bash
python manage.py runserver
```

4. **Acesse no navegador:**
```
http://127.0.0.1:8000/
```

---

## 🧱 1️⃣ Validação de Formulário no Backend

### 📍 Onde ocorre
No arquivo:
```
sgb_usuarios/views.py → função cadastra_usuario()
```

### 🔎 O que é validado
- Todos os campos obrigatórios devem estar preenchidos  
- E-mail deve ter formato válido  
- Senha deve ter **no mínimo 8 caracteres**  
- Nome de usuário não pode já existir  

### 💬 Exemplo de retorno visual
Se algum erro ocorrer, o usuário verá mensagens **Bootstrap alert-danger** no topo da tela, sem perder os dados preenchidos.

---

## 🔐 2️⃣ Autenticação em Duas Etapas (2FA)

### 📍 Onde ocorre
Após o login com usuário e senha:
```
sgb_usuarios/views.py → função login_usuario()
```

### 🔧 Como funciona
1. O usuário faz login com nome de usuário e senha.
2. O sistema gera um **código temporário (TOTP)** com o `pyotp`.
3. Esse código é **enviado para o e-mail do usuário**.
4. O usuário digita o código na tela de verificação.
5. Se o código for válido (dentro de ~30 segundos), o login é concluído.

### 📨 Exemplo de e-mail
```
Assunto: Código de Verificação (2FA)
Seu código temporário é: 583216
```

### ⚠️ Erros comuns
- Código incorreto → exibe mensagem “Código incorreto.”
- Código expirado → gere um novo fazendo login novamente.

---

## 🔄 3️⃣ Recuperação de Senha

### 📍 Onde ocorre
Na URL:
```
/auth/password_reset/
```

### ⚙️ Como usar
1. Clique em **“Esqueceu a senha?”** na tela de login.
2. Digite seu e-mail cadastrado.
3. O Django enviará um **link de redefinição**.

### 🧰 Configuração de e-mail no `settings.py`
```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'seu_email@gmail.com'
EMAIL_HOST_PASSWORD = 'senha_de_app'
DEFAULT_FROM_EMAIL = EMAIL_HOST_USER
```

> 💡 Dica: Gere uma **senha de app** no Gmail para evitar bloqueio de segurança.  
> (Conta Google → Segurança → Senhas de app)

---

## 🧪 Testando as Funcionalidades

| Funcionalidade | Como testar | Resultado esperado |
|----------------|--------------|--------------------|
| Login normal | Acesse `/auth/` e entre com usuário e senha | Redireciona ao sistema |
| 2FA | Após login, verifique o e-mail e insira o código | Login completado |
| Recuperar senha | Acesse `/auth/password_reset/` | Recebe link de redefinição |
| Cadastro inválido | Deixe campos vazios ou e-mail errado | Mostra alertas vermelhos |

---

## 💻 Estrutura principal do projeto

```
SGB/
├── sgb_usuarios/
│   ├── views.py
│   ├── models.py
│   ├── templates/
│   │   ├── indexLogin.html
│   │   ├── indexCadastra.html
│   │   ├── verifica_2fa.html
│   │   └── password_reset.html
│   └── urls.py
└── SGB/
    ├── settings.py
    ├── urls.py
    └── wsgi.py
```

---

# 💡 Proposta de Melhoria: Aba de Perfil do Usuário com Sistema de Patentes Literárias

A proposta consiste na criação de uma **nova aba de perfil de usuário**, voltada à personalização e **gamificação** do sistema, estimulando o engajamento através de um **rankeamento literário** baseado na quantidade de livros cadastrados.

---

## 👤 Informações exibidas no perfil

- **Foto de perfil editável**  
  O usuário poderá enviar ou alterar sua foto, que será armazenada no banco de dados.

- **Dados pessoais**  
  Exibição do nome completo, e-mail e um campo opcional para **descrição pessoal**.

- **Indicador de patente literária**  
  Um **ícone em pixel art** representará o nível atual do usuário.  
  Ao **passar o mouse sobre o ícone**, será exibida uma **legenda** com todas as patentes, seus ícones e o número de livros necessários.

- **Progresso e estatísticas**  
  Exibição da **quantidade de livros cadastrados** e da **posição no ranking geral**.

---

## 🏅 Sistema de Patentes Literárias

A progressão é baseada no total de livros cadastrados.  
Abaixo estão as 10 patentes sugeridas, com nomes inspirados no universo literário:

| Nível | Patente | Livros necessários | Ícone sugerido |
|:----:|:-------------------------|:----------------:|:-----------------------------|
| 1 | **Aprendiz das Letras** | 0–4 | Pena simples |
| 2 | **Leitor Dedicado** | 5–9 | Livro aberto |
| 3 | **Escriba Aprendiz** | 10–19 | Pergaminho e pena |
| 4 | **Guardião dos Livros** | 20–34 | Estante com livros empilhados |
| 5 | **Bibliotecário Experiente** | 35–49 | Livro com marca-páginas dourado |
| 6 | **Curador Literário** | 50–69 | Pena sobre manuscrito |
| 7 | **Mestre das Palavras** | 70–99 | Tomo antigo ornamentado |
| 8 | **Arquivista Real** | 100–149 | Coroa sobre um livro |
| 9 | **Sábio das Escrituras** | 150–249 | Livro mágico com brilho roxo |
| 10 | **Lenda Literária** | 250+ | Ícone dourado com aura luminosa |

---

## ⚙️ Funcionalidades técnicas previstas

- **Upload e armazenamento** de fotos de perfil (`/media/profile_pics/`)
- **Tabela de ranking** atualizada automaticamente
- **Sistema de pontuação** baseado na relação entre `User` e `Livros`
- **Ícone dinâmico de patente** conforme o progresso do usuário
- **Tooltip interativo** exibindo o guia completo das patentes
- **Gráfico de progresso opcional**, em formato de barra ou círculo

---

## 🌟 Benefícios esperados

- Aumento do engajamento e da frequência de uso do sistema  
- Incentivo à contribuição contínua dos usuários  
- Criação de uma **identidade visual temática** e motivadora  
- Fortalecimento do senso de **comunidade e reconhecimento**

---

## 👨‍💻 Autor

**Pedro Henrique Haupt**  
Projeto desenvolvido para disciplina de **Programação Web I — Sistema de Gerenciamento de Biblioteca (SGB)**.  

📧 Contato: pedro.henrique.haupt@gmail.com  
🧠 Framework: Django 5.2.7  
🕓 Última atualização: Outubro/2025
