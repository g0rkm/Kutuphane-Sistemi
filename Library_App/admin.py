from django.contrib import admin

from .models import Book, Loan, Member


@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = ("member_id", "first_name", "last_name", "created_at")
    search_fields = ("member_id", "first_name", "last_name")


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("book_id", "title", "author", "is_local", "category", "created_at")
    search_fields = ("book_id", "title", "author")
    list_filter = ("is_local", "category")


@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    list_display = ("book", "member", "loan_date", "returned_date")
    search_fields = ("book__book_id", "member__member_id")
    list_filter = ("returned_date",)

