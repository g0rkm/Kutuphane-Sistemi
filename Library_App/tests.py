from django.core.exceptions import ValidationError
from django.http import HttpResponse
from django.test import TestCase
from django.utils import timezone

from .models import Book, Loan, Member


class ModelTests(TestCase):
    def test_book_title_author_normalized(self):
        b = Book.objects.create(
            book_id="B1",
            title="the lord of the rings",
            author="j.r.r. tolkien",
            is_local=True,
            category=Book.CategoryChoices.NOVEL,
        )
        self.assertEqual(b.title, "The Lord Of The Rings")
        self.assertEqual(b.author, "J.R.R. Tolkien".title())

    def test_unique_book_id(self):
        Book.objects.create(book_id="X", title="A", author="B", is_local=True, category=Book.CategoryChoices.ACTION)
        with self.assertRaises(Exception):
            Book.objects.create(book_id="X", title="C", author="D", is_local=False, category=Book.CategoryChoices.SCIENCE)

    def test_member_unique(self):
        Member.objects.create(member_id="M1", first_name="Ada", last_name="Lovelace")
        with self.assertRaises(Exception):
            Member.objects.create(member_id="M1", first_name="Alan", last_name="Turing")
    
    def test_member_name_normalization(self):
        m = Member.objects.create(member_id="M9", first_name="mehmet ali", last_name="yılmaz")
        self.assertEqual(m.first_name, "Mehmet Ali")
        self.assertEqual(m.last_name, "Yılmaz")

    def test_single_active_loan(self):
        b = Book.objects.create(book_id="B2", title="T", author="A", is_local=True, category=Book.CategoryChoices.NOVEL)
        m = Member.objects.create(member_id="M2", first_name="A", last_name="B")
        Loan.objects.create(book=b, member=m)
        loan2 = Loan(book=b, member=m)
        with self.assertRaises(ValidationError):
            loan2.full_clean()

    def test_days_since_loan(self):
        b = Book.objects.create(book_id="B3", title="T", author="A", is_local=True, category=Book.CategoryChoices.NOVEL)
        m = Member.objects.create(member_id="M3", first_name="A", last_name="B")
        loan = Loan.objects.create(book=b, member=m)
        loan.loan_date = timezone.now() - timezone.timedelta(days=3, hours=5)
        loan.save(update_fields=["loan_date"])
        self.assertEqual(loan.days_since_loan, 3)


class WorkflowTests(TestCase):
    def setUp(self):
        self.book = Book.objects.create(book_id="B100", title="X", author="Y", is_local=True, category=Book.CategoryChoices.ACTION)
        self.member = Member.objects.create(member_id="MEM100", first_name="Ada", last_name="Lovelace")

    def test_add_book_via_api(self):
        from django.urls import reverse

        resp = self.client.post(reverse("api_create_book"), data={
            "book_id": "B200",
            "title": "Python 101",
            "author": "Guido van Rossum",
            "is_local": True,
            "category": Book.CategoryChoices.EDUCATION,
        })
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(Book.objects.filter(book_id="B200").exists())

    def test_loan_and_return_via_api(self):
        from django.urls import reverse

        # Loan
        resp = self.client.post(reverse("api_create_loan"), data={
            "book_id": self.book.book_id,
            "member_id": self.member.member_id,
        })
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(Loan.objects.filter(book=self.book, returned_date__isnull=True).exists())

        # Return
        resp2 = self.client.post(reverse("api_create_return"), data={
            "book_id": self.book.book_id,
        })
        self.assertEqual(resp2.status_code, 200)
        self.assertFalse(Loan.objects.filter(book=self.book, returned_date__isnull=True).exists())

    def test_login_logout_view(self):
        from django.contrib.auth.models import User
        from django.urls import reverse
        User.objects.create_superuser(username="admin", email="a@a.com", password="pass1234")
        # login
        resp = self.client.post(reverse("login"), data={"username": "admin", "password": "pass1234"})
        from django.urls import reverse as _reverse
        self.assertRedirects(resp, _reverse("view_books"))
        # logout
        resp2 = self.client.get(reverse("logout"))
        self.assertRedirects(resp2, _reverse("view_books"))

# Create your tests here.
