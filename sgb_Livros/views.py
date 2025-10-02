from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from .models import Livros

def show_home(request):
    # return HttpResponse('Olá, Mundito')
    return render(request, 'index.html')

def show_livros(request):
    return render(request, 'livros.html', {})

# def salva_livros(request):
#     titulo_livro = request.POST['titulo_livros']
#     autor_livro = request.POST['autor_livros']
#     editora_livro = request.POST['editora_livros']

#     return render(request, 'livros.html', context={'titulo_livro': titulo_livro})

def cadastra_livros(request):
    if request.method == 'POST':
        livro_id = request.POST['livro_id']
        titulo = request.POST['titulo']
        autor = request.POST['autor']
        ano = request.POST['ano']
        editora = request.POST['editora']

        if livro_id:
            livro = livro_id
            livro.titulo = titulo
            livro.autor = autor
            livro.ano = ano
            livro.editora = editora
            livro.save()
        else:
            Livros.objects.create(
                titulo = titulo,
                autor = autor,
                ano = ano,
                editora = editora
            )

        return redirect('cadastra_livros')
    livros = Livros.objects.all()
    return render(request, 'livros.html', {'livros': livros})

def excluir_livro(request, livro_id):
    livro = get_object_or_404(Livros, id=livro_id)
    livro.delete()
    return redirect('cadastra_livros')

def edita_livro(request, livro_id):
    livro = get_object_or_404(Livros, id=livro_id)
    livros = Livros.objects.all()

    if request.method == 'POST':
        livro.titulo = request.POST['titulo']
        livro.autor = request.POST['autor']
        livro.ano = request.POST['ano']
        livro.editora = request.POST['editora']
        livro.save()
        return redirect('cadastra_livros')

    return render(request, 'livros.html', {'livros': livros, 'livro_editar' : livro})