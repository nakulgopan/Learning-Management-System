# Generated manually for Employment Portal

import django.db.models.deletion
import django_mongodb_backend.fields
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('djangoapp', '0006_faculty_profile_correction'),
    ]

    operations = [
        migrations.CreateModel(
            name='employ_login',
            fields=[
                ('id', django_mongodb_backend.fields.ObjectIdAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('e_fname', models.CharField(max_length=50)),
                ('e_lname', models.CharField(max_length=50)),
                ('e_email', models.EmailField(max_length=254, unique=True)),
                ('e_phone', models.CharField(max_length=50)),
                ('qualification', models.CharField(choices=[('Select', 'Select'), ('B.Tech', 'B.Tech'), ('B.E', 'B.E'), ('M.Tech', 'M.Tech'), ('M.E', 'M.E'), ('M.Sc', 'M.Sc'), ('MCA', 'MCA'), ('MBA', 'MBA'), ('Ph.D', 'Ph.D'), ('Other', 'Other')], default='Select', max_length=20)),
                ('experience', models.CharField(blank=True, default='', max_length=50)),
                ('resume', models.FileField(blank=True, null=True, upload_to='resumes/')),
                ('e_username', models.CharField(max_length=50, unique=True)),
                ('e_password', models.CharField(max_length=50)),
            ],
            options={
                'db_table': 'Employdb',
            },
        ),
        migrations.CreateModel(
            name='JobApplication',
            fields=[
                ('id', django_mongodb_backend.fields.ObjectIdAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('applied_at', models.DateTimeField(auto_now_add=True)),
                ('status', models.CharField(default='submitted', max_length=20)),
                ('applicant', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='applications', to='djangoapp.employ_login')),
                ('notice', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='applications', to='djangoapp.notice')),
            ],
            options={
                'db_table': 'job_application',
                'ordering': ['-applied_at'],
            },
        ),
    ]
