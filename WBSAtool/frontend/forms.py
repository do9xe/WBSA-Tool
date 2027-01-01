from django import forms
from django.db.models import Q
from django.utils import timezone

from backend.models import Area, Street, Timeslot
from django.forms.models import ModelChoiceField

class TimeslotChoiceField(ModelChoiceField):
    def label_from_instance(self, obj):
        return f"{obj.date}, {str(obj.time_from)[:-3]} bis {str(obj.time_to)[:-3]}"


class CollectMenuForm(forms.Form):
    area = forms.ModelChoiceField(queryset=Area.objects.filter(is_parent=True),
                                  label="Fahrzeug",
                                  widget=forms.Select(attrs={'class': 'form-select'}))
    timeslot = TimeslotChoiceField(queryset=Timeslot.objects
                                            .filter(Q(date__gt=timezone.now()) | Q(date=timezone.now(), time_to__gte=timezone.now()))
                                            .order_by("date", "time_from"),
                                   label="Zeitraum",
                                   widget=forms.Select(attrs={'class': 'form-select'}))
    def __init__(self, *args, **kwargs):
        super(CollectMenuForm, self).__init__(*args, **kwargs)
        self.fields['timeslot'].empty_label = None


class StreetForm(forms.ModelForm):
    class Meta:
        model = Street
        exclude = ["osm_imported"]
        titel = "Straße"
    name = forms.CharField(label="Straßenname",
                           max_length=200,
                           widget=forms.TextInput(attrs={'class': 'form-control'}))
    area = forms.ModelChoiceField(label="Gebiet",
                                  queryset=Area.objects.filter(is_parent=False),
                                  widget=forms.Select(attrs={'class': 'form-select'}))


class BulkUpdateStreetForm(forms.Form):
    class Meta:
        titel = "mehrere Straßen bearbeiten"
    area = forms.ModelChoiceField(label="Gebiet",
                                  queryset=Area.objects.filter(is_parent=False),
                                  widget=forms.Select(attrs={'class': 'form-select'}))
    select_row = forms.ModelMultipleChoiceField(queryset=Street.objects.all(),
                                                widget=forms.MultipleHiddenInput)


class AreaForm(forms.ModelForm):
    class Meta:
        model = Area
        exclude = []
        titel = "Gebiet"
    name = forms.CharField(label="Name",
                           max_length=200,
                           widget=forms.TextInput(attrs={'class': 'form-control'}))
    is_parent = forms.BooleanField(label="Ist ein Fahrzeug",
                                   required=False,
                                   widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}))
    parent = forms.ModelChoiceField(label="Fahrzeug",
                                    required=False,
                                    queryset=Area.objects.filter(is_parent=True),
                                    widget=forms.Select(attrs={'class': 'form-select'}))


class TimeslotForm(forms.ModelForm):
    class Meta:
        model = Timeslot
        exclude = ["appointment_count", "is_full"]
        titel = "Abholzeitraum"
    date = forms.DateField(label="Datum",
                           widget=forms.DateInput(attrs={'class': 'form-control w-auto', 'type': 'date'}))
    time_from = forms.TimeField(label="Beginn",
                                widget=forms.TimeInput(format='%H:%M',
                                                       attrs={'class': 'form-control w-auto', 'type': 'time'}))
    time_to = forms.TimeField(label="Ende",
                              widget=forms.TimeInput(format='%H:%M',
                                                     attrs={'class': 'form-control w-auto', 'type': 'time'}))
    appointment_max = forms.IntegerField(label="Maximale Abholungen",
                                         widget=forms.TextInput(attrs={'class': 'form-control w-auto'}))
