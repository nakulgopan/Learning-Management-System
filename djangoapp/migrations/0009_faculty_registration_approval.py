from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('djangoapp', '0008_notice_is_employment'),
    ]

    operations = [
        migrations.AddField(
            model_name='faculty_login',
            name='approval_status',
            field=models.CharField(
                choices=[
                    ('pending_hod', 'Pending HoD approval'),
                    ('pending_principal', 'Pending Principal approval'),
                    ('pending_admin', 'Pending Admin approval'),
                    ('approved', 'Approved'),
                    ('rejected', 'Rejected'),
                ],
                default='approved',
                max_length=20,
            ),
        ),
        migrations.AddField(
            model_name='faculty_login',
            name='approval_hod_note',
            field=models.CharField(blank=True, default='', max_length=255),
        ),
        migrations.AddField(
            model_name='faculty_login',
            name='approval_principal_note',
            field=models.CharField(blank=True, default='', max_length=255),
        ),
        migrations.AddField(
            model_name='faculty_login',
            name='approval_admin_note',
            field=models.CharField(blank=True, default='', max_length=255),
        ),
    ]
