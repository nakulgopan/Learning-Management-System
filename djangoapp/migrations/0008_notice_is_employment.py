# Generated manually

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('djangoapp', '0007_employ_login_jobapplication'),
    ]

    operations = [
        migrations.AddField(
            model_name='notice',
            name='is_employment',
            field=models.BooleanField(default=False),
        ),
    ]
