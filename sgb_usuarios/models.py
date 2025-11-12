from django.db import models
from django.contrib.auth.models import User
import pyotp

class Perfil2FA(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    secret_key = models.CharField(max_length=32, default=pyotp.random_base32)

    def get_otp(self):
        totp = pyotp.TOTP(self.secret_key)
        return totp.now()

class Perfil(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    descricao = models.TextField(blank=True, null=True)
    foto = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    livros_cadastrados = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.user.username

    @property
    def patente(self):
        """Retorna a patente conforme o número de livros cadastrados"""
        n = self.livros_cadastrados
        if n < 5:
            return "Aprendiz das Letras"
        elif n < 10:
            return "Leitor Dedicado"
        elif n < 20:
            return "Escriba Aprendiz"
        elif n < 35:
            return "Guardião dos Livros"
        elif n < 50:
            return "Bibliotecário Experiente"
        elif n < 70:
            return "Curador Literário"
        elif n < 100:
            return "Mestre das Palavras"
        elif n < 150:
            return "Arquivista Real"
        elif n < 250:
            return "Sábio das Escrituras"
        else:
            return "Lenda Literária"