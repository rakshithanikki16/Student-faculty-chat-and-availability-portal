from django.db import migrations


def assign_admin_role(apps, schema_editor):
    User = apps.get_model('users', 'User')
    User.objects.filter(role='', is_staff=True).update(role='admin')
    User.objects.filter(role='', is_superuser=True).update(role='admin')


class Migration(migrations.Migration):

    dependencies = [
        ('users', '0003_restore_admin_role'),
    ]

    operations = [
        migrations.RunPython(assign_admin_role, migrations.RunPython.noop),
    ]
