from __future__ import annotations

from datetime import datetime
from typing import Optional, Any

from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from typing import TYPE_CHECKING
from django.utils import timezone


class Member(models.Model):
    objects = models.Manager()
    member_id = models.CharField(max_length=64, unique=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.first_name} {self.last_name} ({self.member_id})"

    def save(self, *args, **kwargs) -> None:
        # first_name: her kelimenin ilk harfi büyük
        first_name_value = str(self.first_name or "").strip()
        self.first_name = " ".join(word.capitalize() for word in first_name_value.split())
        # last_name: sadece ilk harf büyük, kalan küçük
        last_name_value = str(self.last_name or "").strip()
        self.last_name = (last_name_value[:1].upper() + last_name_value[1:].lower()) if last_name_value else last_name_value
        super().save(*args, **kwargs)


class Book(models.Model):
    objects = models.Manager()
    class CategoryChoices(models.TextChoices):
        ACTION = "Aksiyon", "Aksiyon"
        ADVENTURE = "Macera", "Macera"
        BIOGRAPHY = "Biyografi", "Biyografi"
        CHILDREN = "Çocuk", "Çocuk"
        CLASSICS = "Klasikler", "Klasikler"
        CRIME_HORROR = "Korku", "Korku"
        EDUCATION = "Eğitim", "Eğitim"
        EKONOMICS = "Ekonomi", "Ekonomi"
        ESSAY = "Deneme", "Deneme"
        FANTASY = "Fantastik", "Fantastik"
        HISTORY = "Tarih", "Tarih"
        HUMOR = "Mizah", "Mizah"
        LAW = "Hukuk", "Hukuk"
        MYSTERY = "Gizem", "Gizem"
        NOVEL = "Roman", "Roman"
        OTHER = "Diğer", "Diğer"
        PHILOSOPHY = "Felsefe", "Felsefe"
        POETRY = "Edebiyat", "Edebiyat"
        POETRY_ALT = "Şiir", "Şiir"
        PSYCHOLOGY = "Psikoloji", "Psikoloji"
        RELIGION = "Din", "Din"
        SCIENCE = "Bilim", "Bilim"
        SCIENCE_FICTION = "Bilim Kurgu", "Bilim Kurgu"
        SELF_HELP = "Kişisel Gelişim", "Kişisel Gelişim"
        TECHNOLOGY = "Teknoloji", "Teknoloji"
        THRILLER = "Gerilim", "Gerilim"
        TRAVEL = "Seyahat", "Seyahat"
        YOUNG_ADULT = "Gençlik", "Gençlik"

    class LocalityChoices(models.TextChoices):
        LOCAL = "Yerli", "Yerli"
        FOREIGN = "Yabancı", "Yabancı"

    book_id = models.CharField(max_length=64, unique=True)
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=200)
    is_local = models.CharField(max_length=32, choices=LocalityChoices.choices)
    category = models.CharField(max_length=32, choices=CategoryChoices.choices)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs) -> None:
        # Normalize to Title Case
        title_value = str(self.title or "")
        author_value = str(self.author or "")
        self.title = title_value.title() if title_value else title_value
        self.author = author_value.title() if author_value else author_value
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.title} — {self.author} [{self.book_id}]"

    @property
    def is_on_loan(self) -> bool:
        return self.loan_set.filter(returned_date__isnull=True).exists()


class Loan(models.Model):
    objects = models.Manager()
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    member = models.ForeignKey(Member, on_delete=models.CASCADE)
    loan_date = models.DateTimeField(auto_now_add=True)
    returned_date = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-loan_date"]
        constraints = [
            models.UniqueConstraint(
                fields=["book"],
                condition=Q(returned_date__isnull=True),
                name="unique_active_loan_per_book",
            )
        ]

    def __str__(self) -> str:
        status = "active" if self.returned_date is None else "returned"
        book_title = getattr(self.book, "title", str(self.book))
        member_code = getattr(self.member, "member_id", str(self.member))
        return f"{book_title} -> {member_code} ({status})"

    def clean(self) -> None:
        # Prevent multiple active loans for the same book
        if self.returned_date is None:
            conflict_exists = (
                Loan.objects.filter(book=self.book, returned_date__isnull=True)
                .exclude(pk=self.pk)
                .exists()
            )
            if conflict_exists:
                raise ValidationError({
                    "book": "Bu kitap zaten aktif olarak ödünç verilmiş."
                })

    def save(self, *args, **kwargs) -> None:
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def days_since_loan(self) -> int:
        # Help type checkers: explicitly cast to datetime
        end_time_dt = self.returned_date if self.returned_date else timezone.now()
        loan_date_dt = self.loan_date
        return max(0, (end_time_dt - loan_date_dt).days)

