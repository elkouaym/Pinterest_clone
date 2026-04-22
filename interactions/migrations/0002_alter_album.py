from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('interactions', '0001_initial'),
    ]

    operations = [
        migrations.RenameField(
            model_name='album',
            old_name='titre',
            new_name='nom',
        ),
        migrations.AddField(
            model_name='album',
            name='description',
            field=models.TextField(blank=True),
        ),
        migrations.AddField(
            model_name='album',
            name='couverture',
            field=models.ImageField(blank=True, null=True, upload_to='albums/'),
        ),
    ]
