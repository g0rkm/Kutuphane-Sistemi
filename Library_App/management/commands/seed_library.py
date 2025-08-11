from django.core.management.base import BaseCommand

from Library_App.models import Book, Member


class Command(BaseCommand):
    help = "Seed sample members and books"

    def handle(self, *args, **options):
        members = [
            ("MEM001", "Ada", "Lovelace"),
            ("MEM002", "Alan", "Turing"),
        ]
        for mid, fn, ln in members:
            Member.objects.get_or_create(member_id=mid, defaults={"first_name": fn, "last_name": ln})

        books = [
            ("BK001", "clean code", "robert c. martin", True, Book.CategoryChoices.EDUCATION),
            ("BK002", "foundation", "isaac asimov", False, Book.CategoryChoices.SCIENCE),
            ("BK003", "dune", "frank herbert", False, Book.CategoryChoices.NOVEL),
            ("BK004", "the hobbit", "j.r.r. tolkien", True, Book.CategoryChoices.NOVEL),
        ]
        for bid, title, author, is_local, cat in books:
            Book.objects.get_or_create(
                book_id=bid,
                defaults={"title": title, "author": author, "is_local": is_local, "category": cat},
            )

        self.stdout.write(self.style.SUCCESS("Seed completed."))


