from django.urls import path
from . import views

urlpatterns = [
    path('', views.cadastra_livros, name='cadastra_livros'),
    path('excluir_livro/<int:livro_id>', views.excluir_livro, name='excluir_livro'),
    path('edita_livro/<int:livro_id>', views.edita_livro, name='edita_livro'),
    # path('show_livros', views.show_livros, name='livros')
    # path('salva_livros', views.salva_livros),
    
    path('autores/', views.cadastra_autores, name='cadastra_autores'),
    path('autores/<int:autor_id>/excluir', views.excluir_autor, name='excluir_autor'),
    path('autores/<int:autor_id>/editar', views.edita_autor, name='edita_autor'),
]
