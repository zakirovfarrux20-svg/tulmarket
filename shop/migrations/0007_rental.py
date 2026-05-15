from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('shop', '0006_review_admin_reply_review_reply_date_review_user'),
    ]

    operations = [
        migrations.AlterModelOptions(
            name='product',
            options={'ordering': ['-created_at'], 'verbose_name': 'Инструмент', 'verbose_name_plural': 'Инструменты'},
        ),
        migrations.AlterModelOptions(
            name='productimage',
            options={'ordering': ['order', 'id'], 'verbose_name': 'Фото инструмента', 'verbose_name_plural': 'Фото инструмента'},
        ),
        migrations.AlterModelOptions(
            name='order',
            options={'ordering': ['-created_at'], 'verbose_name': 'Заказ аренды', 'verbose_name_plural': 'Заказы аренды'},
        ),
        migrations.AlterField(
            model_name='category',
            name='icon',
            field=models.CharField(default='🔧', max_length=10, verbose_name='Иконка (emoji)'),
        ),
        migrations.AlterField(
            model_name='product',
            name='price',
            field=models.DecimalField(decimal_places=2, max_digits=10, verbose_name='Цена аренды за сутки'),
        ),
        migrations.AlterField(
            model_name='product',
            name='is_hot',
            field=models.BooleanField(default=False, verbose_name='Хит проката'),
        ),
        migrations.AddField(
            model_name='product',
            name='deposit',
            field=models.DecimalField(blank=True, decimal_places=2, max_digits=10, null=True, verbose_name='Залог'),
        ),
        migrations.AddField(
            model_name='orderitem',
            name='rent_days',
            field=models.PositiveIntegerField(default=1, verbose_name='Срок аренды (дней)'),
        ),
        migrations.AlterField(
            model_name='orderitem',
            name='price',
            field=models.DecimalField(decimal_places=2, max_digits=10, verbose_name='Цена за сутки'),
        ),
        migrations.AlterField(
            model_name='order',
            name='address',
            field=models.TextField(verbose_name='Адрес выдачи / самовывоз'),
        ),
        migrations.AlterField(
            model_name='order',
            name='status',
            field=models.CharField(choices=[('new', 'Новый'), ('processing', 'В обработке'), ('shipped', 'Выдан'), ('delivered', 'Возвращён')], default='new', max_length=20, verbose_name='Статус'),
        ),
    ]
