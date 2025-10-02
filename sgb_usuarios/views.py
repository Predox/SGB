from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.http import HttpResponse
from django.contrib.auth import authenticate, login


def cadastra_usuario(request):
    if request.method == 'GET':
        return render(request, 'indexCadastra.html')
    elif request.method == 'POST':
        nome_usuario = request.POST['nome_usuario']
        primeiroNome = request.POST['primeiroNome']
        ultimoNome = request.POST['ultimoNome']
        email = request.POST['email']
        senha = request.POST['senha']

        usuarios = User.objects.filter(username = nome_usuario).first()

        if usuarios:
            return HttpResponse('Usuário ja cadastrado')
        else:
            usuarios = User.objects.create_user(username = nome_usuario, email = email, password = senha, first_name = primeiroNome, last_name = ultimoNome).save()
            return render(request, 'indexLogin.html')

        
def login_usuario(request):
    if request.method == 'GET':
        return render(request, 'indexLogin.html')

    username = request.POST.get('nome_usuario', '').strip()
    password = request.POST.get('senha', '')

    user = authenticate(request, username=username, password=password)

    if user is None:
        return render(request, 'indexLogin.html', {
            'nome_usuario': username,
            'erro': 'Usuário ou senha inválidos.',
            'tentou': True
        })

    if not user.is_active:
        return render(request, 'indexLogin.html', {
            'nome_usuario': username,
            'erro': 'Conta inativa.',
            'tentou': True
        })

    login(request, user)
    return redirect('cadastra_livros')