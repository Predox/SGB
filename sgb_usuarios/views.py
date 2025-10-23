from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.core.mail import send_mail
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from .models import Perfil2FA
import pyotp

# ==================== CADASTRO ====================

def cadastra_usuario(request):
    if request.method == 'GET':
        return render(request, 'indexCadastra.html')

    elif request.method == 'POST':
        nome_usuario = request.POST.get('nome_usuario', '').strip()
        primeiroNome = request.POST.get('primeiroNome', '').strip()
        ultimoNome = request.POST.get('ultimoNome', '').strip()
        email = request.POST.get('email', '').strip()
        senha = request.POST.get('senha', '').strip()

        # --- Verificações básicas ---
        erros = []

        if not nome_usuario or not primeiroNome or not email or not senha:
            erros.append('Todos os campos obrigatórios devem ser preenchidos.')

        # E-mail válido
        try:
            validate_email(email)
        except ValidationError:
            erros.append('E-mail inválido.')

        # Senha com no mínimo 8 caracteres
        if len(senha) < 8:
            erros.append('A senha deve ter no mínimo 8 caracteres.')

        # Nome de usuário existente
        if User.objects.filter(username=nome_usuario).exists():
            erros.append('Nome de usuário já cadastrado.')

        # E-mail já usado
        if User.objects.filter(email=email).exists():
            erros.append('Este e-mail já está sendo usado por outro usuário.')

        # Se houver erros → retorna pro HTML
        if erros:
            return render(request, 'indexCadastra.html', {
                'erros': erros,
                'dados': {
                    'nome_usuario': nome_usuario,
                    'primeiroNome': primeiroNome,
                    'ultimoNome': ultimoNome,
                    'email': email
                }
            })

        # --- Criação do usuário ---
        User.objects.create_user(
            username=nome_usuario,
            email=email,
            password=senha,
            first_name=primeiroNome,
            last_name=ultimoNome
        )

        sucesso = 'Cadastro realizado com sucesso! Faça login abaixo.'
        return render(request, 'indexLogin.html', {'sucesso': sucesso})


# ==================== LOGIN ====================

def login_usuario(request):
    if request.method == 'GET':
        return render(request, 'indexLogin.html')

    username = request.POST.get('nome_usuario', '').strip()
    password = request.POST.get('senha', '').strip()

    # --- Validação de campos obrigatórios ---
    if not username or not password:
        return render(request, 'indexLogin.html', {
            'erro': 'Preencha todos os campos para continuar.',
            'nome_usuario': username,
            'tentou': True
        })

    # --- Autenticação ---
    user = authenticate(request, username=username, password=password)

    if user is None:
        return render(request, 'indexLogin.html', {
            'erro': 'Usuário ou senha inválidos.',
            'nome_usuario': username,
            'tentou': True
        })

    if not user.is_active:
        return render(request, 'indexLogin.html', {
            'erro': 'Conta inativa.',
            'nome_usuario': username,
            'tentou': True
        })

    # 🔐 Cria perfil 2FA se não existir
    perfil, _ = Perfil2FA.objects.get_or_create(user=user)

    # 🔑 Gera código 2FA temporário
    totp = pyotp.TOTP(perfil.secret_key)
    codigo = totp.now()

    # 📩 Envia o código por e-mail
    send_mail(
        'Código de Verificação (2FA)',
        f'Seu código temporário é: {codigo}',
        'pedro.henrique.haupt@gmail.com',
        [user.email],
    )

    # Para debug local (mostra o código no terminal)
    print(f'🔐 Código 2FA para {user.username}: {codigo}')

    request.session['usuario_2fa'] = user.id
    return redirect('verifica_2fa')


# ==================== VERIFICA 2FA ====================

def verifica_2fa(request):
    if request.method == "POST":
        codigo = request.POST.get("codigo")
        usuario_id = request.session.get("usuario_2fa")

        if not usuario_id:
            return redirect("login")

        perfil = Perfil2FA.objects.get(user_id=usuario_id)
        totp = pyotp.TOTP(perfil.secret_key)

        if totp.verify(codigo, valid_window=1):
            user = User.objects.get(id=usuario_id)
            user.backend = "django.contrib.auth.backends.ModelBackend"
            login(request, user)
            del request.session["usuario_2fa"]
            return redirect("cadastra_livros")
        else:
            return render(request, "verifica_2fa.html", {"erro": "Código incorreto."})

    return render(request, "verifica_2fa.html")


# ==================== LOGOUT ====================

def logout_usuario(request):
    logout(request)
    return render(request, 'indexLogin.html')
