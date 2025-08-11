from __future__ import annotations

from django import forms
from django.core.exceptions import ValidationError

from .models import Book, Member


class MemberForm(forms.ModelForm):
    new_member_id = forms.CharField(max_length=64, label="Üye ID")

    class Meta:
        model = Member
        fields = ["first_name", "last_name"]  # member_id dışarıda tutulacak

    def clean_new_member_id(self):
        val = self.cleaned_data["new_member_id"].strip()
        if Member.objects.filter(member_id=val).exists():
            raise ValidationError("Bu üye ID zaten kullanımda.")
        return val

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.member_id = self.cleaned_data["new_member_id"]
        if commit:
            instance.save()
        return instance


class ExistingMemberForm(forms.Form):
    existing_member_id = forms.CharField(max_length=64, label="Üye ID")

    def clean_existing_member_id(self) -> str:
        value = self.cleaned_data["existing_member_id"]
        if not Member.objects.filter(member_id=value).exists():
            raise ValidationError("Bu üye bulunamadı.")
        return value


class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ["book_id", "title", "author", "is_local", "category"]

    def clean_book_id(self) -> str:
        book_id = self.cleaned_data["book_id"]
        if Book.objects.filter(book_id=book_id).exists():
            raise ValidationError("Bu kitap ID'si zaten mevcut.")
        return book_id


class BookSearchForm(forms.Form):
    q = forms.CharField(label="Ara (ID/Başlık/Yazar)", required=False)


