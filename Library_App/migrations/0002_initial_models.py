from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("Library_App", "0001_initial"),
    ]

    operations = [
        migrations.DeleteModel(name="Rental"),
        migrations.DeleteModel(name="Book"),
        migrations.DeleteModel(name="Category"),
        migrations.CreateModel(
            name="Member",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("member_id", models.CharField(max_length=64, unique=True)),
                ("first_name", models.CharField(max_length=100)),
                ("last_name", models.CharField(max_length=100)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
        ),
        migrations.CreateModel(
            name="Book",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("book_id", models.CharField(max_length=64, unique=True)),
                ("title", models.CharField(max_length=200)),
                ("author", models.CharField(max_length=200)),
                ("is_local", models.BooleanField(default=True)),
                (
                    "category",
                    models.CharField(
                        choices=[
                            ("Action", "Action"),
                            ("Science", "Science"),
                            ("Novel", "Novel"),
                            ("Education", "Education"),
                            ("History", "History"),
                        ],
                        max_length=32,
                    ),
                ),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
        ),
        migrations.CreateModel(
            name="Loan",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("loan_date", models.DateTimeField(auto_now_add=True)),
                ("returned_date", models.DateTimeField(blank=True, null=True)),
                ("book", models.ForeignKey(on_delete=models.deletion.CASCADE, to="Library_App.book")),
                ("member", models.ForeignKey(on_delete=models.deletion.CASCADE, to="Library_App.member")),
            ],
            options={"ordering": ["-loan_date"]},
        ),
    ]


