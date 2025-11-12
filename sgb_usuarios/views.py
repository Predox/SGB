from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.core.mail import send_mail
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from .models import Perfil2FA
from .models import Perfil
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

    # Cria perfil 2FA se não existir
    perfil, _ = Perfil2FA.objects.get_or_create(user=user)

    # Gera código 2FA temporário
    totp = pyotp.TOTP(perfil.secret_key)
    codigo = totp.now()

    # Envia o código por e-mail
    send_mail(
        'Código de Verificação (2FA)',
        f'Seu código temporário é: {codigo}',
        'pedro.henrique.haupt@gmail.com',
        [user.email],
    )

    # Para debug local (mostra o código no terminal)
    print(f' Código 2FA para {user.username}: {codigo}')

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

        if totp.verify(codigo, valid_window=4):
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

# ==================== PERFIL ====================

@login_required
def perfil(request):
    usuario = request.user
    livros_cadastrados = usuario.livros.count()

    # Definir patentes e seus intervalos
    patentes = [
        ("Aprendiz das Letras", 0, 4),
        ("Leitor Dedicado", 5, 9),
        ("Escriba Aprendiz", 10, 19),
        ("Guardião dos Livros", 20, 34),
        ("Bibliotecário Experiente", 35, 49),
        ("Curador Literário", 50, 69),
        ("Mestre das Palavras", 70, 99),
        ("Arquivista Real", 100, 149),
        ("Sábio das Escrituras", 150, 249),
        ("Lenda Literária", 250, float('inf')),
    ]

    # Determinar patente atual e progresso
    patente_atual = patentes[0][0]
    progresso = 0
    livros_para_proxima = 0

    for i, (nome, minimo, maximo) in enumerate(patentes):
        if minimo <= livros_cadastrados <= maximo:
            patente_atual = nome
            # calcula o progresso dentro da faixa
            faixa_total = maximo - minimo + 1
            progresso = ((livros_cadastrados - minimo) / faixa_total) * 100
            # livros restantes até a próxima patente
            if i + 1 < len(patentes):
                livros_para_proxima = patentes[i + 1][1] - livros_cadastrados
            else:
                livros_para_proxima = 0
            break

    contexto = {
        'usuario': usuario,
        'livros_cadastrados': livros_cadastrados,
        'patente': patente_atual,
        'progresso': int(progresso),
        'livros_restantes': livros_para_proxima,
    }

    return render(request, 'perfil.html', contexto)



@login_required
def perfil_usuario(request):
    perfil, created = Perfil.objects.get_or_create(user=request.user)
    livros_count = request.user.livros.count()

    # Definição das patentes
    patentes = [
        ("Aprendiz das Letras", 0),
        ("Leitor Dedicado", 5),
        ("Escriba Aprendiz", 10),
        ("Guardião dos Livros", 20),
        ("Bibliotecário Experiente", 35),
        ("Curador Literário", 50),
        ("Mestre das Palavras", 70),
        ("Arquivista Real", 100),
        ("Sábio das Escrituras", 150),
        ("Lenda Literária", 250),
    ]

    patente_atual = patentes[0][0]
    proximo_limite = patentes[1][1]
    for i, (nome, limite) in enumerate(patentes):
        if livros_count >= limite:
            patente_atual = nome
            if i + 1 < len(patentes):
                proximo_limite = patentes[i + 1][1]
        else:
            break

    progresso = min(int((livros_count / proximo_limite) * 100), 100)

    # ==================== RANKING ====================
    ranking = (
        Perfil.objects
        .select_related('user')
        .annotate(total_livros=Count('user__livros'))
        .order_by('-total_livros')[:10]
    )   

    context = {
        'perfil': perfil,
        'livros_count': livros_count,
        'patente_atual': patente_atual,
        'progresso': progresso,
        'proximo_limite': proximo_limite,
        'ranking': ranking,
    }

    return render(request, 'perfil.html', context)


@login_required
def editar_perfil(request):
    perfil, created = Perfil.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        descricao = request.POST.get('descricao')
        foto = request.FILES.get('foto')

        perfil.descricao = descricao
        if foto:
            perfil.foto = foto
        perfil.save()

        return redirect('perfil_usuario')

    return render(request, 'editar_perfil.html', {'perfil': perfil})

