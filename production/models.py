from django.db import models
from django.contrib.auth.models import AbstractUser


class Utilisateur(AbstractUser):
    ROLES = [('Admin', 'Admin'), ('Manager', 'Manager'), ('Operateur', 'Opérateur')]
    role = models.CharField(max_length=20, choices=ROLES, default='Operateur')

    class Meta:
        verbose_name = 'Utilisateur'


class Categorie(models.Model):
    nom_categorie = models.CharField(max_length=50, unique=True, verbose_name='Nom Catégorie')

    class Meta:
        verbose_name = 'Catégorie'
        ordering = ['nom_categorie']

    def __str__(self):
        return self.nom_categorie


class Machine(models.Model):
    STATUTS = [
        ('Disponible', 'Disponible'),
        ('En maintenance', 'En maintenance'),
        ('En panne', 'En panne'),
    ]
    code_machine = models.CharField(max_length=50, primary_key=True, verbose_name='Code Machine')
    nom_poste = models.CharField(max_length=50, verbose_name='Nom Poste')
    capacite = models.DecimalField(max_digits=15, decimal_places=2, verbose_name='Capacité')
    statut = models.CharField(max_length=50, choices=STATUTS, default='Disponible')
    commentaires = models.TextField(blank=True, default='')

    class Meta:
        ordering = ['nom_poste']

    def __str__(self):
        return f"{self.code_machine} — {self.nom_poste}"


class Operateur(models.Model):
    STATUTS = [
        ('Disponible', 'Disponible'),
        ('Absent', 'Absent'),
        ('En congé', 'En congé'),
    ]
    code_operateur = models.CharField(max_length=50, primary_key=True, verbose_name='Code Opérateur')
    nom = models.CharField(max_length=50)
    prenom = models.CharField(max_length=50, verbose_name='Prénom')
    statut_op = models.CharField(max_length=50, choices=STATUTS, default='Disponible', verbose_name='Statut')
    competences = models.CharField(max_length=100, verbose_name='Compétences')

    class Meta:
        ordering = ['nom', 'prenom']

    def __str__(self):
        return f"{self.prenom} {self.nom}"


class MotifArret(models.Model):
    id_arret = models.CharField(max_length=50, primary_key=True, verbose_name="ID Arrêt")
    libelle = models.CharField(max_length=50, verbose_name='Libellé')

    class Meta:
        verbose_name = "Motif d'arrêt"

    def __str__(self):
        return self.libelle


class Produit(models.Model):
    STATUTS = [('Actif', 'Actif'), ('Inactif', 'Inactif')]
    UNITES = [
        ('pièce', 'pièce'), ('kg', 'kg'), ('litre', 'litre'),
        ('mètre', 'mètre'), ('cm', 'cm'), ('g', 'g'),
    ]
    code_produit = models.CharField(max_length=50, primary_key=True, verbose_name='Code Produit')
    designation = models.CharField(max_length=100, verbose_name='Désignation')
    unite_mesure = models.CharField(max_length=50, choices=UNITES, verbose_name='Unité Mesure')
    temps_fabrication = models.DecimalField(max_digits=15, decimal_places=2, verbose_name='Temps Fabrication (h)')
    statut = models.CharField(max_length=50, choices=STATUTS, default='Actif')
    categorie = models.ForeignKey(Categorie, on_delete=models.PROTECT, verbose_name='Catégorie')

    class Meta:
        ordering = ['designation']

    def __str__(self):
        return f"{self.code_produit} — {self.designation}"


class OrdreFabrication(models.Model):
    STATUTS = [
        ('Planifié', 'Planifié'),
        ('En cours', 'En cours'),
        ('En pause', 'En pause'),
        ('Terminé', 'Terminé'),
        ('Annulé', 'Annulé'),
    ]
    PRIORITES = [('Basse', 'Basse'), ('Normale', 'Normale'), ('Urgente', 'Urgente')]

    num_of = models.CharField(max_length=50, primary_key=True, verbose_name='Numéro OF')
    qte_a_produire = models.IntegerField(verbose_name='Qté à produire')
    qte_produite = models.IntegerField(default=0, verbose_name='Qté produite')
    qte_rebutee = models.IntegerField(default=0, verbose_name='Qté rebutée')
    date_creation = models.DateField(auto_now_add=True, verbose_name='Date création')
    date_debut_prevue = models.DateField(verbose_name='Date début prévue')
    date_fin_prevue = models.DateField(null=True, blank=True, verbose_name='Date fin prévue')
    heure_debut_reelle = models.TimeField(null=True, blank=True, verbose_name='Heure début réelle')
    heure_fin_reelle = models.TimeField(null=True, blank=True, verbose_name='Heure fin réelle')
    statut = models.CharField(max_length=50, choices=STATUTS, default='Planifié')
    priorite = models.CharField(max_length=50, choices=PRIORITES, default='Normale', verbose_name='Priorité')
    machine = models.ForeignKey(Machine, on_delete=models.PROTECT, verbose_name='Machine')
    produit = models.ForeignKey(Produit, on_delete=models.PROTECT, verbose_name='Produit')
    commentaires = models.TextField(blank=True, default='')
    operateurs = models.ManyToManyField(Operateur, through='Travailler', blank=True, verbose_name='Opérateurs')

    class Meta:
        ordering = ['-date_creation']
        verbose_name = 'Ordre de Fabrication'

    def __str__(self):
        return self.num_of

    def taux_conformite(self):
        if self.qte_a_produire == 0:
            return 0
        return round((self.qte_produite / self.qte_a_produire) * 100, 1)

    @classmethod
    def generate_num_of(cls):
        from datetime import date
        year = date.today().year
        count = cls.objects.filter(num_of__startswith=f'OF-{year}-').count()
        return f'OF-{year}-{count + 1:03d}'


class Travailler(models.Model):
    operateur = models.ForeignKey(Operateur, on_delete=models.CASCADE)
    ordre = models.ForeignKey(OrdreFabrication, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('operateur', 'ordre')


class Subir(models.Model):
    ordre = models.ForeignKey(OrdreFabrication, on_delete=models.CASCADE, related_name='arrets')
    motif = models.ForeignKey(MotifArret, on_delete=models.PROTECT)
    heure_debut_arret = models.TimeField(verbose_name="Heure début arrêt")
    heure_fin_arret = models.TimeField(null=True, blank=True, verbose_name="Heure fin arrêt")
    commentaires = models.CharField(max_length=200, default='')

    class Meta:
        unique_together = ('ordre', 'motif')
        verbose_name = "Arrêt"
