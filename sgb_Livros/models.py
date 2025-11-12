from django.db import models
from django.contrib.auth.models import User

class Autor(models.Model):
    nome = models.CharField(max_length=150)
    data_nascimento = models.DateField(blank=True, null=True)
    nacionalidade = models.CharField(max_length=50, blank=True, null=True)

    def __str__(self):
        return self.nome

class Livro(models.Model):
    titulo = models.CharField(max_length=255)
    autor = models.CharField(max_length=255)
    ano_publicacao = models.IntegerField(null=True, blank=True)
    editora = models.CharField(max_length=255, null=True, blank=True)
    
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='livros', null=True, blank=True)

    def __str__(self):
        return self.titulo
    

    