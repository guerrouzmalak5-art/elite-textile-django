from django.urls import path
from . import views

urlpatterns = [
    # Dashboard
    path('', views.dashboard, name='dashboard'),

    # Machines
    path('machines/', views.machines_list, name='machines'),
    path('machines/create/', views.machine_create, name='machine_create'),
    path('machines/<str:pk>/edit/', views.machine_edit, name='machine_edit'),
    path('machines/<str:pk>/delete/', views.machine_delete, name='machine_delete'),

    # Operateurs
    path('operateurs/', views.operateurs_list, name='operateurs'),
    path('operateurs/create/', views.operateur_create, name='operateur_create'),
    path('operateurs/<str:pk>/edit/', views.operateur_edit, name='operateur_edit'),
    path('operateurs/<str:pk>/delete/', views.operateur_delete, name='operateur_delete'),

    # Produits
    path('produits/', views.produits_list, name='produits'),
    path('produits/create/', views.produit_create, name='produit_create'),
    path('produits/<str:pk>/edit/', views.produit_edit, name='produit_edit'),
    path('produits/<str:pk>/delete/', views.produit_delete, name='produit_delete'),

    # Categories
    path('categories/', views.categories_list, name='categories'),
    path('categories/create/', views.categorie_create, name='categorie_create'),
    path('categories/<int:pk>/edit/', views.categorie_edit, name='categorie_edit'),
    path('categories/<int:pk>/delete/', views.categorie_delete, name='categorie_delete'),

    # Ordres de Fabrication
    path('of/', views.of_list, name='of_list'),
    path('of/create/', views.of_create, name='of_create'),
    path('of/<str:pk>/', views.of_detail, name='of_detail'),
    path('of/<str:pk>/edit/', views.of_edit, name='of_edit'),
    path('of/<str:pk>/delete/', views.of_delete, name='of_delete'),
    path('of/<str:pk>/statut/', views.of_statut, name='of_statut'),
    path('of/<str:pk>/arret/', views.of_arret_create, name='of_arret_create'),

    # Rapports
    path('rapports/', views.rapports, name='rapports'),

    # Motifs arret
    path('motifs/', views.motifs_list, name='motifs'),
    path('motifs/create/', views.motif_create, name='motif_create'),
    path('motifs/<str:pk>/delete/', views.motif_delete, name='motif_delete'),
]
