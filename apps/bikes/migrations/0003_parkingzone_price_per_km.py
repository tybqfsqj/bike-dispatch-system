from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('bikes', '0002_parkingzone_center_lat_parkingzone_center_lng_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='parkingzone',
            name='price_per_km',
            field=models.DecimalField(decimal_places=2, default=2.0, max_digits=6, verbose_name='收费标准(元/公里)'),
        ),
    ]
