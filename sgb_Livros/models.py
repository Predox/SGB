from django.db import models

class Livros(models.Model):
    titulo = models.CharField(max_length=200)
    autor = models.CharField(max_length=150)
    ano = models.PositiveIntegerField(max_length=4)
    editora = models.CharField(max_length=150, blank=True, null=True)


