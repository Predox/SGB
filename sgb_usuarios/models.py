from django.db import models
from django.contrib.auth.models import User
import pyotp

class Perfil2FA(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    secret_key = models.CharField(max_length=32, default=pyotp.random_base32)

    def get_otp(self):
        totp = pyotp.TOTP(self.secret_key)
        return totp.now()
