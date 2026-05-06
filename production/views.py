from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q, Sum
from django.core.paginator import Paginator
from datetime import date, timedelta

from .models import (Machine, Operateur, Produit, Categorie,
                     OrdreFabrication, MotifArret, Subir, Travailler)
from .forms import (MachineForm, OperateurForm, ProduitForm, CategorieForm,
                    OrdreFabricationForm, StatutOFForm, ArretForm, MotifArretForm)


# ─── DASHBOARD ───────────────────────────────────────────────────
@login_required
def dashboard(request):
    today = date.today()
    ofs = OrdreFabrication.objects.all()

    kpis = {
        'total_of': ofs.count(),
        'en_cours': ofs.filter(statut='En cours').count(),
        'planifie': ofs.filter(statut='Planifié').count(),
        'termine': ofs.filter(statut='Terminé').count(),
        'machines_dispo': Machine.objects.filter(statut='Disponible').count(),
        'machines_total': Machine.objects.count(),
        'operateurs_dispo': Operateur.objects.filter(statut_op='Disponible').count(),
        'operateurs_total': Operateur.objects.count(),
    }

    # OFs récents
    recents = ofs.select_related('produit', 'machine').order_by('-date_creation')[:8]

    # Répartition statuts
    statut_data = list(ofs.values('statut').annotate(n=Count('statut')).order_by('statut'))

    # OFs urgents en cours
    urgents = ofs.filter(priorite='Urgente', statut__in=['Planifié', 'En cours']).select_related('produit', 'machine')[:5]

    return render(request, 'production/dashboard.html', {
        'kpis': kpis,
        'recents': recents,
        'statut_data': statut_data,
        'urgents': urgents,
    })


# ─── MACHINES ────────────────────────────────────────────────────
@login_required
def machines_list(request):
    q = request.GET.get('q', '')
    qs = Machine.objects.all()
    if q:
        qs = qs.filter(Q(code_machine__icontains=q) | Q(nom_poste__icontains=q))
    paginator = Paginator(qs, 10)
    page = paginator.get_page(request.GET.get('page'))
    return render(request, 'production/machines.html', {'page_obj': page, 'q': q})


@login_required
def machine_create(request):
    form = MachineForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Machine créée avec succès.')
        return redirect('machines')
    return render(request, 'production/form.html', {'form': form, 'title': 'Nouvelle Machine', 'back': 'machines'})


@login_required
def machine_edit(request, pk):
    obj = get_object_or_404(Machine, pk=pk)
    form = MachineForm(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        messages.success(request, 'Machine mise à jour.')
        return redirect('machines')
    return render(request, 'production/form.html', {'form': form, 'title': f'Modifier {pk}', 'back': 'machines'})


@login_required
def machine_delete(request, pk):
    obj = get_object_or_404(Machine, pk=pk)
    if request.method == 'POST':
        if OrdreFabrication.objects.filter(machine=obj).exists():
            messages.error(request, 'Cette machine est utilisée dans des OFs.')
        else:
            obj.delete()
            messages.success(request, 'Machine supprimée.')
        return redirect('machines')
    return render(request, 'production/confirm_delete.html', {'obj': obj, 'back': 'machines'})


# ─── OPERATEURS ──────────────────────────────────────────────────
@login_required
def operateurs_list(request):
    q = request.GET.get('q', '')
    qs = Operateur.objects.all()
    if q:
        qs = qs.filter(Q(code_operateur__icontains=q) | Q(nom__icontains=q) | Q(prenom__icontains=q))
    paginator = Paginator(qs, 10)
    page = paginator.get_page(request.GET.get('page'))
    return render(request, 'production/operateurs.html', {'page_obj': page, 'q': q})


@login_required
def operateur_create(request):
    form = OperateurForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Opérateur créé avec succès.')
        return redirect('operateurs')
    return render(request, 'production/form.html', {'form': form, 'title': 'Nouvel Opérateur', 'back': 'operateurs'})


@login_required
def operateur_edit(request, pk):
    obj = get_object_or_404(Operateur, pk=pk)
    form = OperateurForm(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        messages.success(request, 'Opérateur mis à jour.')
        return redirect('operateurs')
    return render(request, 'production/form.html', {'form': form, 'title': f'Modifier {pk}', 'back': 'operateurs'})


@login_required
def operateur_delete(request, pk):
    obj = get_object_or_404(Operateur, pk=pk)
    if request.method == 'POST':
        if Travailler.objects.filter(operateur=obj).exists():
            messages.error(request, 'Cet opérateur est affecté à des OFs.')
        else:
            obj.delete()
            messages.success(request, 'Opérateur supprimé.')
        return redirect('operateurs')
    return render(request, 'production/confirm_delete.html', {'obj': obj, 'back': 'operateurs'})


# ─── PRODUITS ────────────────────────────────────────────────────
@login_required
def produits_list(request):
    q = request.GET.get('q', '')
    qs = Produit.objects.select_related('categorie')
    if q:
        qs = qs.filter(Q(code_produit__icontains=q) | Q(designation__icontains=q))
    paginator = Paginator(qs, 10)
    page = paginator.get_page(request.GET.get('page'))
    return render(request, 'production/produits.html', {'page_obj': page, 'q': q})


@login_required
def produit_create(request):
    form = ProduitForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Produit créé avec succès.')
        return redirect('produits')
    return render(request, 'production/form.html', {'form': form, 'title': 'Nouveau Produit', 'back': 'produits'})


@login_required
def produit_edit(request, pk):
    obj = get_object_or_404(Produit, pk=pk)
    form = ProduitForm(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        messages.success(request, 'Produit mis à jour.')
        return redirect('produits')
    return render(request, 'production/form.html', {'form': form, 'title': f'Modifier {pk}', 'back': 'produits'})


@login_required
def produit_delete(request, pk):
    obj = get_object_or_404(Produit, pk=pk)
    if request.method == 'POST':
        if OrdreFabrication.objects.filter(produit=obj).exists():
            messages.error(request, 'Ce produit est utilisé dans des OFs.')
        else:
            obj.delete()
            messages.success(request, 'Produit supprimé.')
        return redirect('produits')
    return render(request, 'production/confirm_delete.html', {'obj': obj, 'back': 'produits'})


# ─── CATEGORIES ──────────────────────────────────────────────────
@login_required
def categories_list(request):
    cats = Categorie.objects.annotate(nb_produits=Count('produit'))
    return render(request, 'production/categories.html', {'categories': cats})


@login_required
def categorie_create(request):
    form = CategorieForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Catégorie créée.')
        return redirect('categories')
    return render(request, 'production/form.html', {'form': form, 'title': 'Nouvelle Catégorie', 'back': 'categories'})


@login_required
def categorie_edit(request, pk):
    obj = get_object_or_404(Categorie, pk=pk)
    form = CategorieForm(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        messages.success(request, 'Catégorie mise à jour.')
        return redirect('categories')
    return render(request, 'production/form.html', {'form': form, 'title': f'Modifier {obj}', 'back': 'categories'})


@login_required
def categorie_delete(request, pk):
    obj = get_object_or_404(Categorie, pk=pk)
    if request.method == 'POST':
        if Produit.objects.filter(categorie=obj).exists():
            messages.error(request, 'Cette catégorie contient des produits.')
        else:
            obj.delete()
            messages.success(request, 'Catégorie supprimée.')
        return redirect('categories')
    return render(request, 'production/confirm_delete.html', {'obj': obj, 'back': 'categories'})


# ─── ORDRES DE FABRICATION ───────────────────────────────────────
@login_required
def of_list(request):
    q = request.GET.get('q', '')
    statut = request.GET.get('statut', '')
    priorite = request.GET.get('priorite', '')
    qs = OrdreFabrication.objects.select_related('produit', 'machine')
    if q:
        qs = qs.filter(Q(num_of__icontains=q) | Q(produit__designation__icontains=q))
    if statut:
        qs = qs.filter(statut=statut)
    if priorite:
        qs = qs.filter(priorite=priorite)
    paginator = Paginator(qs, 10)
    page = paginator.get_page(request.GET.get('page'))
    return render(request, 'production/of_list.html', {
        'page_obj': page, 'q': q, 'statut': statut, 'priorite': priorite,
        'statuts': OrdreFabrication.STATUTS, 'priorites': OrdreFabrication.PRIORITES,
    })


@login_required
def of_create(request):
    initial = {'num_of': OrdreFabrication.generate_num_of()}
    form = OrdreFabricationForm(request.POST or None, initial=initial)
    if form.is_valid():
        form.save()
        messages.success(request, f"OF {form.cleaned_data['num_of']} créé.")
        return redirect('of_list')
    return render(request, 'production/form.html', {'form': form, 'title': 'Nouvel OF', 'back': 'of_list'})


@login_required
def of_detail(request, pk):
    of = get_object_or_404(OrdreFabrication.objects.select_related('produit', 'machine'), pk=pk)
    arrets = of.arrets.select_related('motif')
    ops = Travailler.objects.filter(ordre=of).select_related('operateur')
    return render(request, 'production/of_detail.html', {'of': of, 'arrets': arrets, 'ops': ops})


@login_required
def of_edit(request, pk):
    obj = get_object_or_404(OrdreFabrication, pk=pk)
    form = OrdreFabricationForm(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        messages.success(request, 'OF mis à jour.')
        return redirect('of_detail', pk=pk)
    return render(request, 'production/form.html', {'form': form, 'title': f'Modifier {pk}', 'back': 'of_list'})


@login_required
def of_delete(request, pk):
    obj = get_object_or_404(OrdreFabrication, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, 'OF supprimé.')
        return redirect('of_list')
    return render(request, 'production/confirm_delete.html', {'obj': obj, 'back': 'of_list'})


@login_required
def of_statut(request, pk):
    of = get_object_or_404(OrdreFabrication, pk=pk)
    form = StatutOFForm(request.POST or None, initial={'statut': of.statut})
    if form.is_valid():
        d = form.cleaned_data
        of.statut = d['statut']
        if d.get('qte_produite') is not None:
            of.qte_produite = d['qte_produite']
        if d.get('qte_rebutee') is not None:
            of.qte_rebutee = d['qte_rebutee']
        if d.get('heure_debut'):
            of.heure_debut_reelle = d['heure_debut']
        if d.get('heure_fin'):
            of.heure_fin_reelle = d['heure_fin']
        of.save()
        messages.success(request, f'Statut mis à jour : {of.statut}')
        return redirect('of_detail', pk=pk)
    return render(request, 'production/form.html', {'form': form, 'title': f'Changer statut — {pk}', 'back': 'of_list'})


@login_required
def of_arret_create(request, pk):
    of = get_object_or_404(OrdreFabrication, pk=pk)
    form = ArretForm(request.POST or None)
    if form.is_valid():
        arret = form.save(commit=False)
        arret.ordre = of
        arret.save()
        messages.success(request, "Arrêt enregistré.")
        return redirect('of_detail', pk=pk)
    return render(request, 'production/form.html', {'form': form, 'title': f'Enregistrer arrêt — {pk}', 'back': 'of_list'})


# ─── MOTIFS ARRET ────────────────────────────────────────────────
@login_required
def motifs_list(request):
    motifs = MotifArret.objects.all()
    return render(request, 'production/motifs.html', {'motifs': motifs})


@login_required
def motif_create(request):
    form = MotifArretForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Motif créé.')
        return redirect('motifs')
    return render(request, 'production/form.html', {'form': form, 'title': "Nouveau Motif d'Arrêt", 'back': 'motifs'})


@login_required
def motif_delete(request, pk):
    obj = get_object_or_404(MotifArret, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, 'Motif supprimé.')
        return redirect('motifs')
    return render(request, 'production/confirm_delete.html', {'obj': obj, 'back': 'motifs'})


# ─── RAPPORTS ────────────────────────────────────────────────────
@login_required
def rapports(request):
    ofs = OrdreFabrication.objects.all()

    # Résumé statuts
    statuts = list(ofs.values('statut').annotate(n=Count('statut')))

    # Taux conformité global
    termine = ofs.filter(statut='Terminé')
    total_a_produire = sum(o.qte_a_produire for o in termine) or 1
    total_produit = sum(o.qte_produite for o in termine)
    taux_global = round(total_produit / total_a_produire * 100, 1)

    # Top machines (nb OFs)
    top_machines = list(
    Machine.objects.annotate(nb_of=Count('ordrefabrication'))
        .order_by('-nb_of')[:5]
        .values('code_machine', 'nom_poste', 'statut', 'nb_of')
    )

    # Top produits
    top_produits = list(
    Produit.objects.annotate(nb_of=Count('ordrefabrication'))
        .order_by('-nb_of')[:5]
        .values('code_produit', 'designation', 'nb_of')
    )

    # Arrêts par motif
    arrets = list(
        Subir.objects.values('motif__libelle').annotate(n=Count('id')).order_by('-n')
    )

    return render(request, 'production/rapports.html', {
        'statuts': statuts,
        'taux_global': taux_global,
        'top_machines': top_machines,
        'top_produits': top_produits,
        'arrets': arrets,
        'total_of': ofs.count(),
        'total_termine': termine.count(),
    })
