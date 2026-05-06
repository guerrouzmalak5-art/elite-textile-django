from django import forms
from .models import Machine, Operateur, Produit, Categorie, OrdreFabrication, MotifArret, Subir, Travailler


class MachineForm(forms.ModelForm):
    class Meta:
        model = Machine
        fields = ['code_machine', 'nom_poste', 'capacite', 'statut', 'commentaires']
        widgets = {
            'commentaires': forms.Textarea(attrs={'rows': 3}),
            'code_machine': forms.TextInput(attrs={'placeholder': 'ex: MCH-001'}),
        }


class OperateurForm(forms.ModelForm):
    class Meta:
        model = Operateur
        fields = ['code_operateur', 'nom', 'prenom', 'statut_op', 'competences']
        widgets = {
            'code_operateur': forms.TextInput(attrs={'placeholder': 'ex: OP-001'}),
        }


class ProduitForm(forms.ModelForm):
    class Meta:
        model = Produit
        fields = ['code_produit', 'designation', 'unite_mesure', 'temps_fabrication', 'statut', 'categorie']
        widgets = {
            'code_produit': forms.TextInput(attrs={'placeholder': 'ex: PRD-001'}),
        }


class CategorieForm(forms.ModelForm):
    class Meta:
        model = Categorie
        fields = ['nom_categorie']


class OrdreFabricationForm(forms.ModelForm):
    operateurs = forms.ModelMultipleChoiceField(
        queryset=Operateur.objects.filter(statut_op='Disponible'),
        widget=forms.CheckboxSelectMultiple,
        required=False,
        label='Opérateurs affectés'
    )

    class Meta:
        model = OrdreFabrication
        fields = [
            'num_of', 'produit', 'machine', 'qte_a_produire',
            'date_debut_prevue', 'date_fin_prevue', 'priorite',
            'commentaires', 'operateurs'
        ]
        widgets = {
            'date_debut_prevue': forms.DateInput(attrs={'type': 'date'}),
            'date_fin_prevue': forms.DateInput(attrs={'type': 'date'}),
            'commentaires': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields['num_of'].disabled = True
            self.fields['operateurs'].initial = self.instance.operateurs.all()
            self.fields['operateurs'].queryset = Operateur.objects.all()

    def save(self, commit=True):
        instance = super().save(commit=commit)
        if commit:
            operateurs = self.cleaned_data.get('operateurs', [])
            instance.travailler_set.all().delete()
            for op in operateurs:
                Travailler.objects.get_or_create(operateur=op, ordre=instance)
        return instance


class StatutOFForm(forms.Form):
    statut = forms.ChoiceField(choices=OrdreFabrication.STATUTS, label='Nouveau statut')
    qte_produite = forms.IntegerField(min_value=0, required=False, label='Qté produite')
    qte_rebutee = forms.IntegerField(min_value=0, required=False, label='Qté rebutée')
    heure_debut = forms.TimeField(widget=forms.TimeInput(attrs={'type': 'time'}), required=False, label='Heure début réelle')
    heure_fin = forms.TimeField(widget=forms.TimeInput(attrs={'type': 'time'}), required=False, label='Heure fin réelle')


class ArretForm(forms.ModelForm):
    class Meta:
        model = Subir
        fields = ['motif', 'heure_debut_arret', 'heure_fin_arret', 'commentaires']
        widgets = {
            'heure_debut_arret': forms.TimeInput(attrs={'type': 'time'}),
            'heure_fin_arret': forms.TimeInput(attrs={'type': 'time'}),
        }


class MotifArretForm(forms.ModelForm):
    class Meta:
        model = MotifArret
        fields = ['id_arret', 'libelle']
        widgets = {
            'id_arret': forms.TextInput(attrs={'placeholder': 'ex: ARR-001'}),
        }
