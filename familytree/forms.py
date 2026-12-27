from django import forms
from django.forms import ModelForm

from .models import Note, Person


class NoteForm(ModelForm):
    class Meta:
        model = Note
        fields = ["author_name", "body", "author", "person", "family"]


class EditPersonForm(ModelForm):
    notes1 = forms.CharField(max_length=1200, required=False, strip=False, widget=forms.Textarea(attrs={"rows": 3}))
    notes2 = forms.CharField(max_length=1200, required=False, strip=False, widget=forms.Textarea(attrs={"rows": 3}))
    notes3 = forms.CharField(max_length=1200, required=False, strip=False, widget=forms.Textarea(attrs={"rows": 3}))

    class Meta:
        model = Person
        fields = [
            "first",
            "nickname",
            "last",
            "maiden",
            "middle",
            "birthdate",
            "birthdate_note",
            "birthplace",
            "education",
            "work",
            "interests",
            "current_location",
            "notes1",
            "notes2",
            "notes3",
            "deathdate",
            "deathdate_note",
        ]
        labels = {
            "deathdate": "Death date",
            "deathdate_note": "Death date note",
        }
