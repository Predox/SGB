# from django.shortcuts import render, redirect, get_object_or_404
# from django.http import HttpResponse
# from .models import Livros

# def show_home(request):
#     # return HttpResponse('Olá, Mundito')
#     return render(request, 'index.html')

# def show_livros(request):
#     return render(request, 'livros.html', {})

# # def salva_livros(request):
# #     titulo_livro = request.POST['titulo_livros']
# #     autor_livro = request.POST['autor_livros']
# #     editora_livro = request.POST['editora_livros']

# #     return render(request, 'livros.html', context={'titulo_livro': titulo_livro})

# def cadastra_livross(request):
#     if request.method == 'POST':
#         livro_id = request.POST['livro_id']
#         titulo = request.POST['titulo']
#         autor = request.POST['autor']
#         ano = request.POST['ano']
#         editora = request.POST['editora']

#         if livro_id:
#             livro = livro_id
#             livro.titulo = titulo
#             livro.autor = autor
#             livro.ano = ano
#             livro.editora = editora
#             livro.save()
#         else:
#             Livros.objects.create(
#                 titulo = titulo,
#                 autor = autor,
#                 ano = ano,
#                 editora = editora
#             )

#         return redirect('cadastra_livross')
#     livros = Livros.objects.all()
#     return render(request, 'livros.html', {'livros': livros})

# def excluir_livro(request, livro_id):
#     livro = get_object_or_404(Livros, id=livro_id)
#     livro.delete()
#     return redirect('cadastra_livross')

# def edita_livro(request, livro_id):
#     livro = get_object_or_404(Livros, id=livro_id)
#     livros = Livros.objects.all()

#     if request.method == 'POST':
#         livro.titulo = request.POST['titulo']
#         livro.autor = request.POST['autor']
#         livro.ano = request.POST['ano']
#         livro.editora = request.POST['editora']
#         livro.save()
#         return redirect('cadastra_livross')

#     return render(request, 'livros.html', {'livros': livros, 'livro_editar' : livro})


#=========================V2==================================#

from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from .models import Livro, Autor
from django.contrib.auth.decorators import login_required


# def salva_livros(request):
#     titulo_livro = request.POST['titulo_livro']
#     autor_livro = request.POST['autor_livro']
#     editora_livro = request.POST['editora_livro']
#     return render(request, 'livros.html', context = {'titulo_livro': titulo_livro})
#     #return HttpResponse('Livro salvo!' + titulo_livro)

@login_required
def cadastra_livros(request):
    if request.method == 'POST':
        livro_id = request.POST['livro_id']
        titulo = request.POST['titulo']
        autor_nome = request.POST['autor'].strip()  # limpa espaços extras
        ano = request.POST['ano']
        editora = request.POST['editora']

        # 🔍 busca autor existente ignorando maiúsculas/minúsculas
        autor_existente = Autor.objects.filter(nome__iexact=autor_nome).first()
        if autor_existente:
            autor = autor_existente
        else:
            autor = Autor.objects.create(nome=autor_nome)

        if livro_id:  # Edita livro existente
            livro = get_object_or_404(Livro, id=livro_id)
            livro.titulo = titulo
            livro.autor = autor
            livro.ano = ano
            livro.editora = editora
            livro.save()
        else:  # Cria novo livro
            Livro.objects.create(
                titulo=titulo,
                autor=autor.nome,
                ano_publicacao=ano,
                editora=editora,
                usuario=request.user
            )

        return redirect('cadastra_livros')

    # objects é o gerenciador do Django que serve para consultar o banco.
    # all() é uma função que retorna todos os registros da tabela livro. (mesma coisa que o SELECT em Banco de Dados).
    livros = Livro.objects.all()
    autores = Autor.objects.all().order_by('nome')
    return render(request, 'livros.html', {'livros': livros, 'autores': autores})

@login_required
def excluir_livro(request, livro_id):
    # get_object_or_404() esta função busca no banco de dados um objeto da tabela Livro cujo campo id seja igual a livro_id. Se encontrar, retorna o objeto e guarda na variável livro. Se não encontrar, retorna uma página 404.
    livro = get_object_or_404(Livro, id=livro_id)
    livro.delete()
    return redirect('cadastra_livros')

@login_required
def edita_livro(request, livro_id):
    livro = get_object_or_404(Livro, id=livro_id)
    livros = Livro.objects.all()
    autores = Autor.objects.all().order_by('nome')

    if request.method == "POST":
        livro.titulo = request.POST['titulo']

        autor_nome = request.POST['autor'].strip()
        autor_existente = Autor.objects.filter(nome__iexact=autor_nome).first()
        if autor_existente:
            autor = autor_existente
        else:
            autor = Autor.objects.create(nome=autor_nome)

        livro.autor = autor
        livro.ano = request.POST['ano']
        livro.editora = request.POST['editora']
        livro.save()
        return redirect('cadastra_livros')
    
    return render(request, 'livros.html', {'livros': livros, 'autores': autores, 'livro_editar': livro})

# ========================== AUTOR =============================

# ==================== CADASTRA ====================
def cadastra_autores(request):
    autores = Autor.objects.all().order_by('nome')

    if request.method == 'POST':
        autor_id = request.POST.get('autor_id')
        nome = request.POST.get('nome', '').strip()
        data_nascimento = request.POST.get('data_nascimento') or None
        nacionalidade = request.POST.get('nacionalidade', '').strip()

        if autor_id:
            autor = get_object_or_404(Autor, id=autor_id)
        else:
            autor, _ = Autor.objects.get_or_create(nome=nome)

        # atualiza campos (inclusive se foi get_or_create)
        autor.nome = nome
        autor.data_nascimento = data_nascimento
        autor.nacionalidade = nacionalidade
        autor.save()

        # cria livros se preenchidos
        titulos = request.POST.getlist('livro_titulo[]')
        anos    = request.POST.getlist('livro_ano[]')
        editoras= request.POST.getlist('livro_editora[]')

        for t, a, e in zip(titulos, anos, editoras):
            t = (t or '').strip()
            if not t:
                continue  # ignora grupos vazios
            ano_int = int(a) if (a and a.isdigit()) else None
            Livro.objects.create(
                titulo=t,
                autor=autor.nome,
                ano_publicacao=ano_int or 0,
                editora=(e or '').strip() or None
            )


        return redirect('cadastra_autores')

    return render(request, 'autores.html', {'autores': autores})

# ==================== EXCLUIR ====================
def excluir_autor(request, autor_id):
    autor = get_object_or_404(Autor, id=autor_id)
    autor.delete()
    return redirect('cadastra_autores')

# ==================== EDITA ====================
def edita_autor(request, autor_id):
    autor = get_object_or_404(Autor, id=autor_id)
    autores = Autor.objects.all().order_by('nome')

    if request.method == 'POST':
        autor.nome = request.POST.get('nome', '').strip()
        autor.data_nascimento = request.POST.get('data_nascimento') or None
        autor.nacionalidade = request.POST.get('nacionalidade', '').strip()
        autor.save()

        # mesma lógica do Passo 4 para criar livros novos (opcional)
        titulos = request.POST.getlist('livro_titulo[]')
        anos    = request.POST.getlist('livro_ano[]')
        editoras= request.POST.getlist('livro_editora[]')
        for t, a, e in zip(titulos, anos, editoras):
            t = (t or '').strip()
            if not t:
                continue
            ano_int = int(a) if (a and a.isdigit()) else None
            Livro.objects.create(
                titulo=t,
                autor=autor,
                ano=ano_int or 0,
                editora=(e or '').strip() or None
            )

        return redirect('cadastra_autores')

    return render(request, 'autores.html', {'autores': autores, 'autor_editar': autor})
