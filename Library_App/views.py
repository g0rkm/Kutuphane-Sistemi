from datetime import datetime

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import user_passes_test
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST
from django.views.generic import ListView
from django.shortcuts import get_object_or_404, redirect
from .models import Member
from .forms import MemberForm

from .forms import (
    BookForm,
    BookSearchForm,
    ExistingMemberForm,
    MemberForm,
)
from .models import Book, Loan, Member


def _navbar_context(request=None):
    return {
        "show_nav": True,
        "user": getattr(request, "user", None),
    }


# ---------- Welcome ----------
def welcome_maybe(request):

    if not request.session.get('seen_welcome', False):
        return render(request, "welcome.html")
    
    return redirect("view_books")

def set_welcome_seen(request):
    if request.method == 'POST':
        request.session['seen_welcome'] = True
        return JsonResponse({'status': 'ok'})
    return JsonResponse({'status': 'error'}, status=400)

# ---------- Pages ----------
@user_passes_test(lambda u: u.is_authenticated and (u.is_staff or u.is_superuser), login_url="login")
def loan_return_page(request):
    context = {
        **_navbar_context(request),
        "book_search_form": BookSearchForm(request.GET or None),
        "existing_member_form": ExistingMemberForm(),
        "new_member_form": MemberForm(),
    }

    # Search
    books = Book.objects.all()
    q = request.GET.get("q", "").strip()
    if q:
        books = books.filter(
            Q(book_id__icontains=q) | Q(title__icontains=q) | Q(author__icontains=q)
        )
    context["books"] = books.order_by("title")[:50]

    # Active loans
    active_loans = (
        Loan.objects.select_related("book", "member")
        .filter(returned_date__isnull=True)
        .order_by("-loan_date")
    )
    context["active_loans"] = active_loans
    return render(request, "loan_return.html", context)


@user_passes_test(lambda u: u.is_authenticated and (u.is_staff or u.is_superuser), login_url="login")
def add_book_page(request):
    if request.method == "POST":
        form = BookForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Kitap eklendi.")
            return redirect("add_book")
    else:
        form = BookForm()
    return render(request, "add_book.html", {**_navbar_context(request), "form": form})


class BooksListView(ListView):
    model = Book
    paginate_by = 10
    template_name = "view_books.html"

    def get_queryset(self):
        qs = Book.objects.all().order_by("title")
        is_local = self.request.GET.get("is_local")
        category = self.request.GET.get("category")
        q = self.request.GET.get("q", "").strip()
        if is_local in {"Yerli", "Yabancı"}:
            qs = qs.filter(is_local=is_local)
        if category:
            qs = qs.filter(category=category)
        if q:
            qs = qs.filter(
                Q(title__icontains=q) | Q(author__icontains=q) | Q(book_id__icontains=q)
            )
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            **_navbar_context(self.request),
            "q": self.request.GET.get("q", ""),
            "is_local": self.request.GET.get("is_local"),
            "category": self.request.GET.get("category"),
        })
        return ctx


def view_books_page(request):
    return BooksListView.as_view()(request)


# ---------- Actions (HTML) ----------
@user_passes_test(lambda u: u.is_authenticated and (u.is_staff or u.is_superuser), login_url="login")
@require_POST
def action_loan(request):
    use_existing = request.POST.get("use_existing") == "1"
    book_id = request.POST.get("book_id")
    book = get_object_or_404(Book, book_id=book_id)
    if book.is_on_loan:
        messages.error(request, "Kitap zaten ödünçte.")
        return redirect("loan_return")

    if use_existing:
        form = ExistingMemberForm(request.POST)
        if form.is_valid():
            member = get_object_or_404(Member, member_id=form.cleaned_data["existing_member_id"])
        else:
            messages.error(request, form.errors.as_text())
            return redirect("loan_return")
    else:
        form = MemberForm(request.POST)
        if form.is_valid():
            member = form.save()
        else:
            messages.error(request, form.errors.as_text())
            return redirect("loan_return")

    Loan.objects.create(book=book, member=member)
    messages.success(request, "Ödünç verme işlemi başarılı.")
    return redirect("loan_return")


@user_passes_test(lambda u: u.is_authenticated and (u.is_staff or u.is_superuser), login_url="login")
@require_POST
def action_return(request):
    loan_id = request.POST.get("loan_id")
    loan = get_object_or_404(Loan, id=loan_id, returned_date__isnull=True)
    loan.returned_date = timezone.now()
    loan.save(update_fields=["returned_date"])
    messages.success(request, "İade işlemi başarılı.")
    return redirect("loan_return")


# ---------- JSON API ----------
@require_GET
def api_list_books(request):
    qs = Book.objects.all()
    is_local = request.GET.get("is_local")
    category = request.GET.get("category")
    q = request.GET.get("q")
    if is_local in {"true", "false"}:
        qs = qs.filter(is_local=(is_local == "true"))
    if category:
        qs = qs.filter(category=category)
    if q:
        qs = qs.filter(
            Q(title__icontains=q) | Q(author__icontains=q) | Q(book_id__icontains=q)
        )
    data = [
        {
            "book_id": b.book_id,
            "title": b.title,
            "author": b.author,
            "is_local": b.is_local,
            "category": b.category,
            "is_on_loan": b.is_on_loan,
        }
        for b in qs
    ]
    return JsonResponse({"results": data})


@user_passes_test(lambda u: u.is_authenticated and (u.is_staff or u.is_superuser))
@require_POST
def api_create_book(request):
    form = BookForm(request.POST)
    if form.is_valid():
        book = form.save()
        return JsonResponse({"ok": True, "book_id": book.book_id})
    return JsonResponse({"ok": False, "errors": form.errors}, status=400)


@user_passes_test(lambda u: u.is_authenticated and (u.is_staff or u.is_superuser))
@require_POST
def api_create_loan(request):
    book_id = request.POST.get("book_id")
    member_id = request.POST.get("member_id")
    first_name = request.POST.get("first_name")
    last_name = request.POST.get("last_name")

    book = get_object_or_404(Book, book_id=book_id)
    if book.is_on_loan:
        return JsonResponse({"ok": False, "error": "Kitap zaten ödünçte."}, status=400)

    if member_id:
        member = get_object_or_404(Member, member_id=member_id)
    else:
        if not (first_name and last_name and request.POST.get("new_member_id")):
            return JsonResponse({"ok": False, "error": "Üye bilgileri eksik."}, status=400)
        member = Member.objects.create(
            member_id=request.POST.get("new_member_id"),
            first_name=first_name,
            last_name=last_name,
        )

    Loan.objects.create(book=book, member=member)
    return JsonResponse({"ok": True})


@user_passes_test(lambda u: u.is_authenticated and (u.is_staff or u.is_superuser))
@require_POST
def api_create_return(request):
    book_id = request.POST.get("book_id")
    book = get_object_or_404(Book, book_id=book_id)
    loan = Loan.objects.filter(book=book, returned_date__isnull=True).first()
    if not loan:
        return JsonResponse({"ok": False, "error": "Aktif ödünç bulunamadı."}, status=400)
    loan.returned_date = timezone.now()
    loan.save(update_fields=["returned_date"])
    return JsonResponse({"ok": True})


# ---------- Auth & Users ----------
def login_view(request):
    if request.user.is_authenticated:
        return redirect("view_books")
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user and (user.is_staff or user.is_superuser):
            login(request, user)
            messages.success(request, f"Merhaba, {user.username}")
            return redirect("view_books")
        messages.error(request, "Giriş başarısız. Yetkili kullanıcı gerekli.")
    return render(request, "login.html", {"show_nav": True})


def logout_view(request):
    if request.user.is_authenticated:
        logout(request)
    messages.success(request, "Çıkış yapıldı.")
    return redirect("view_books")


@user_passes_test(lambda u: u.is_authenticated and (u.is_staff or u.is_superuser), login_url="login")
def user_list_view(request):
    if request.method == "POST":
        form = MemberForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Yeni üye başarıyla eklendi.")
            return redirect("user_list")
        else:
            messages.error(request, "Üye eklenirken hata oluştu.")
    else:
        form = MemberForm()

    members = Member.objects.all().order_by("-created_at")
    context = {**_navbar_context(request), "members": members, "form": form}
    return render(request, "user_list.html", context)


@user_passes_test(lambda u: u.is_authenticated and (u.is_staff or u.is_superuser), login_url="login")
def user_delete_view(request, member_id):
    member = get_object_or_404(Member, pk=member_id)
    member.delete()
    messages.success(request, f"{member.first_name} {member.last_name} silindi.")
    return redirect("user_list")

@user_passes_test(lambda u: u.is_authenticated and (u.is_staff or u.is_superuser), login_url="login")
def book_delete_view(request, book_id):
    book = get_object_or_404(Book, book_id=book_id)
    book.delete()
    messages.success(request, f"'{book.title}' kitabı başarıyla silindi.")
    return redirect("view_books")

