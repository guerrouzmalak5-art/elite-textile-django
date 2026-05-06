from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Utilisateur, Categorie, Machine, Operateur, MotifArret, Produit, OrdreFabrication, Travailler, Subir

admin.site.register(Utilisateur, UserAdmin)
admin.site.register(Categorie)
admin.site.register(Machine)
admin.site.register(Operateur)
admin.site.register(MotifArret)
admin.site.register(Produit)
admin.site.register(OrdreFabrication)
admin.site.register(Travailler)
admin.site.register(Subir)
