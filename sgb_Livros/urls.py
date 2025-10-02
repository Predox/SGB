from django.urls import path
from . import views

urlpatterns = [
    path('', views.cadastra_livros, name='cadastra_livros'),
    path('excluir_livro/<int:livro_id>', views.excluir_livro, name='excluir_livro'),
    path('edita_livro/<int:livro_id>', views.edita_livro, name='edita_livro'),
    # path('show_livros', views.show_livros, name='livros')
    # path('salva_livros', views.salva_livros),
    
]
