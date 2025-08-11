from django.db import migrations, models
import django.db.models.expressions


class Migration(migrations.Migration):
    dependencies = [
        ("Library_App", "0002_initial_models"),
    ]

    operations = [
        migrations.AddConstraint(
            model_name="loan",
            constraint=models.UniqueConstraint(
                fields=("book",),
                condition=django.db.models.expressions.Q(("returned_date__isnull", True)),
                name="unique_active_loan_per_book",
            ),
        ),
    ]


