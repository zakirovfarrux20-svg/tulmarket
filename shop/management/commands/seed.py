from django.core.management.base import BaseCommand
from shop.models import Category, Product


CATEGORIES = [
    ('Перфораторы и отбойные молотки', 'perforators', '⚒️'),
    ('Дрели и шуруповёрты', 'drills', '🔩'),
    ('Болгарки и пилы', 'grinders', '⚙️'),
    ('Бензо- и электроинструмент', 'gas-power', '🪚'),
    ('Сварочное оборудование', 'welders', '🔥'),
    ('Строительная техника', 'construction', '🚜'),
    ('Измерительные приборы', 'measure', '📏'),
    ('Генераторы и компрессоры', 'power', '⚡'),
]


PRODUCTS = [
    # Перфораторы
    {
        'category': 'perforators', 'name': 'Bosch GBH 2-26 DRE', 'slug': 'bosch-gbh-2-26-dre',
        'brand': 'Bosch', 'short_description': 'Перфоратор SDS-Plus, 800 Вт, 2.7 Дж',
        'description': 'Профессиональный перфоратор для бетона, кирпича и металла. Реверс, регулировка оборотов, три режима работы.',
        'features': 'Патрон SDS-Plus\nМощность 800 Вт\nЭнергия удара 2.7 Дж\n3 режима\nРеверс\nПылесборник',
        'price': 90000, 'deposit': 1000000,
        'stock': 6, 'is_new': True, 'is_hot': True, 'rating': 4.9,
        'image_url': 'https://images.unsplash.com/photo-1572981779307-38b8cabb2407?w=800',
    },
    {
        'category': 'perforators', 'name': 'Makita HR2470', 'slug': 'makita-hr2470',
        'brand': 'Makita', 'short_description': 'Перфоратор SDS-Plus 780 Вт',
        'description': 'Лёгкий и надёжный перфоратор для бытовых и полупрофессиональных задач.',
        'features': 'Патрон SDS-Plus\nМощность 780 Вт\nЭнергия удара 2.4 Дж\n3 режима\nКейс',
        'price': 80000, 'deposit': 900000,
        'stock': 8, 'is_hot': True, 'rating': 4.8,
        'image_url': 'https://images.unsplash.com/photo-1581244277943-fe4a9c777189?w=800',
    },
    {
        'category': 'perforators', 'name': 'Makita HM1213C — отбойный молоток', 'slug': 'makita-hm1213c',
        'brand': 'Makita', 'short_description': 'Отбойный молоток SDS-Max, 1510 Вт',
        'description': 'Мощный отбойный молоток для демонтажа стен, бетона и асфальта.',
        'features': 'Патрон SDS-Max\nМощность 1510 Вт\nЭнергия удара 18.6 Дж\nАнтивибрационная система\nВес 9.7 кг',
        'price': 250000, 'deposit': 3000000,
        'stock': 3, 'rating': 4.9, 'is_new': True,
        'image_url': 'https://images.unsplash.com/photo-1504148455328-c376907d081c?w=800',
    },

    # Дрели и шуруповёрты
    {
        'category': 'drills', 'name': 'DeWalt DCD791D2 — аккумуляторная дрель', 'slug': 'dewalt-dcd791d2',
        'brand': 'DeWalt', 'short_description': '18В, 2 АКБ, бесщёточный двигатель',
        'description': 'Профессиональная аккумуляторная дрель-шуруповёрт для строительства и ремонта.',
        'features': 'Напряжение 18В\nБесщёточный двигатель\n2 АКБ Li-Ion 2 А·ч\nКрутящий момент 70 Н·м\nLED-подсветка\nКейс',
        'price': 70000, 'deposit': 1200000,
        'stock': 10, 'is_hot': True, 'rating': 4.8,
        'image_url': 'https://images.unsplash.com/photo-1530124566582-a618bc2615dc?w=800',
    },
    {
        'category': 'drills', 'name': 'Bosch GSB 13 RE', 'slug': 'bosch-gsb-13-re',
        'brand': 'Bosch', 'short_description': 'Сетевая ударная дрель 600 Вт',
        'description': 'Универсальная сетевая ударная дрель для дома: сверление дерева, металла, кирпича.',
        'features': 'Мощность 600 Вт\nПатрон БЗП 13 мм\nУдарный режим\nРеверс',
        'price': 45000, 'deposit': 400000,
        'stock': 15, 'is_new': True, 'rating': 4.6,
        'image_url': 'https://images.unsplash.com/photo-1426927308491-6380b6a9936f?w=800',
    },
    {
        'category': 'drills', 'name': 'Makita DDF485 — шуруповёрт', 'slug': 'makita-ddf485',
        'brand': 'Makita', 'short_description': '18В аккумуляторный шуруповёрт',
        'description': 'Компактный шуруповёрт с мощным мотором для сборки мебели и работ по дереву.',
        'features': 'Напряжение 18В\nБесщёточный\n2 скорости\nКрутящий момент 50 Н·м\n21 ступень момента',
        'price': 50000, 'deposit': 700000,
        'stock': 12, 'rating': 4.7,
        'image_url': 'https://images.unsplash.com/photo-1581147036329-eaeb3a9d31a3?w=800',
    },

    # Болгарки и пилы
    {
        'category': 'grinders', 'name': 'Makita GA9020 — болгарка 230 мм', 'slug': 'makita-ga9020',
        'brand': 'Makita', 'short_description': 'УШМ 230 мм, 2200 Вт',
        'description': 'Профессиональная болгарка для резки металла, бетона и камня.',
        'features': 'Диск 230 мм\nМощность 2200 Вт\n6600 об/мин\nДополнительная рукоятка',
        'price': 70000, 'deposit': 600000,
        'stock': 9, 'is_hot': True, 'rating': 4.8,
        'image_url': 'https://images.unsplash.com/photo-1581094488379-6c0f6b8d77d6?w=800',
    },
    {
        'category': 'grinders', 'name': 'Bosch GWS 750-125', 'slug': 'bosch-gws-750-125',
        'brand': 'Bosch', 'short_description': 'УШМ 125 мм, 750 Вт',
        'description': 'Компактная и надёжная болгарка для бытовых задач.',
        'features': 'Диск 125 мм\nМощность 750 Вт\n11000 об/мин\nЗащитный кожух',
        'price': 40000, 'deposit': 300000,
        'stock': 18, 'is_new': True, 'rating': 4.7,
        'image_url': 'https://images.unsplash.com/photo-1530124566582-a618bc2615dc?w=800',
    },
    {
        'category': 'grinders', 'name': 'Makita 5008MG — циркулярная пила', 'slug': 'makita-5008mg',
        'brand': 'Makita', 'short_description': 'Циркулярка 210 мм, 1800 Вт',
        'description': 'Профессиональная циркулярная пила с магниевым основанием для распила дерева.',
        'features': 'Диск 210 мм\nМощность 1800 Вт\nГлубина пропила 75 мм\nРегулировка угла до 50°',
        'price': 110000, 'deposit': 1500000,
        'stock': 4, 'rating': 4.8,
        'image_url': 'https://images.unsplash.com/photo-1597490748907-eee4d83beed6?w=800',
    },

    # Бензо- и электроинструмент
    {
        'category': 'gas-power', 'name': 'Stihl MS 180 — бензопила', 'slug': 'stihl-ms-180',
        'brand': 'Stihl', 'short_description': 'Бытовая бензопила, шина 35 см',
        'description': 'Лёгкая и надёжная бензопила для дачи и сада.',
        'features': 'Мощность 1.5 кВт\nШина 35 см\nОбъём двигателя 31.8 см³\nВес 4.1 кг',
        'price': 130000, 'deposit': 1500000,
        'stock': 5, 'is_hot': True, 'rating': 4.8,
        'image_url': 'https://images.unsplash.com/photo-1503602642458-232111445657?w=800',
    },
    {
        'category': 'gas-power', 'name': 'Husqvarna 128R — бензокоса', 'slug': 'husqvarna-128r',
        'brand': 'Husqvarna', 'short_description': 'Бензотриммер 0.8 кВт',
        'description': 'Универсальная бензокоса для покоса травы, кустов и мелкой поросли.',
        'features': 'Мощность 0.8 кВт\nОбъём 28 см³\nРазборная штанга\nВес 5 кг',
        'price': 150000, 'deposit': 2000000,
        'stock': 4, 'is_new': True, 'rating': 4.7,
        'image_url': 'https://images.unsplash.com/photo-1592978487860-d28aa6e8c20a?w=800',
    },
    {
        'category': 'gas-power', 'name': 'Makita UR3501 — электрический триммер', 'slug': 'makita-ur3501',
        'brand': 'Makita', 'short_description': 'Электрический триммер 1000 Вт',
        'description': 'Тихий и лёгкий электрический триммер для аккуратной стрижки газона.',
        'features': 'Мощность 1000 Вт\nШирина скашивания 350 мм\nВес 4.4 кг',
        'price': 60000, 'deposit': 600000,
        'stock': 7, 'rating': 4.6,
        'image_url': 'https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=800',
    },

    # Сварочное оборудование
    {
        'category': 'welders', 'name': 'Сварочный инвертор Ресанта САИ-220', 'slug': 'resanta-sai-220',
        'brand': 'Ресанта', 'short_description': 'MMA-инвертор, 220 А',
        'description': 'Компактный сварочный инвертор для электродов 2-5 мм. Hot Start, Anti-Stick.',
        'features': 'Ток 10–220 А\nНапряжение 140–260 В\nЭлектроды 2–5 мм\nHot Start / Anti-Stick',
        'price': 80000, 'deposit': 800000,
        'stock': 6, 'is_hot': True, 'rating': 4.7,
        'image_url': 'https://images.unsplash.com/photo-1581092580497-e0d23cbdf1dc?w=800',
    },
    {
        'category': 'welders', 'name': 'Сварочный полуавтомат Fubag IRMIG 200', 'slug': 'fubag-irmig-200',
        'brand': 'Fubag', 'short_description': 'MIG/MAG полуавтомат, 200 А',
        'description': 'Полуавтомат для сварки проволокой по стали и нержавейке.',
        'features': 'MIG/MAG/MMA\nТок до 200 А\nПроволока 0.6–1.0 мм\nКатушка 5 кг\nГорелка 3 м',
        'price': 200000, 'deposit': 2500000,
        'stock': 3, 'rating': 4.8, 'is_new': True,
        'image_url': 'https://images.unsplash.com/photo-1581090700227-1e37b190418e?w=800',
    },

    # Строительная техника
    {
        'category': 'construction', 'name': 'Бетоносмеситель Limex 165 LS', 'slug': 'limex-165-ls',
        'brand': 'Limex', 'short_description': 'Бетоносмеситель 165 л, 800 Вт',
        'description': 'Бетоносмеситель с венцовым приводом для дачных и стройплощадочных работ.',
        'features': 'Объём барабана 165 л\nМощность 800 Вт\nВес 76 кг\nКолёса для перевозки',
        'price': 180000, 'deposit': 1500000,
        'stock': 3, 'is_hot': True, 'rating': 4.7,
        'image_url': 'https://images.unsplash.com/photo-1503387762-592deb58ef4e?w=800',
    },
    {
        'category': 'construction', 'name': 'Виброплита Honda GX160', 'slug': 'honda-gx160-plate',
        'brand': 'Honda', 'short_description': 'Бензиновая виброплита 90 кг',
        'description': 'Виброплита для уплотнения щебня, песка и грунта. Двигатель Honda GX160.',
        'features': 'Двигатель Honda GX160 4.8 л.с.\nУсилие 20 кН\nВес 90 кг\nПлита 50×42 см',
        'price': 350000, 'deposit': 4000000,
        'stock': 2, 'rating': 4.9, 'is_new': True,
        'image_url': 'https://images.unsplash.com/photo-1581094288338-2314dddb7ece?w=800',
    },
    {
        'category': 'construction', 'name': 'Леса строительные секционные', 'slug': 'scaffolding-section',
        'brand': 'Сибин', 'short_description': 'Рамные строительные леса, секция 2 м',
        'description': 'Сборные рамные леса для фасадных и отделочных работ. Цена за секцию.',
        'features': 'Высота секции 2 м\nГрузоподъёмность 200 кг/м²\nГорячее цинкование\nДеревянный настил',
        'price': 50000, 'deposit': 500000,
        'stock': 30, 'rating': 4.5,
        'image_url': 'https://images.unsplash.com/photo-1503387837-b154d5074bd2?w=800',
    },

    # Измерительные приборы
    {
        'category': 'measure', 'name': 'Лазерный нивелир Bosch GLL 3-80', 'slug': 'bosch-gll-3-80',
        'brand': 'Bosch', 'short_description': 'Нивелир с тремя плоскостями 360°',
        'description': 'Профессиональный самовыравнивающийся лазерный построитель плоскостей.',
        'features': '3 плоскости 360°\nТочность ±0.2 мм/м\nДальность 30 м\nЗащита IP54\nКейс',
        'price': 150000, 'deposit': 2000000,
        'stock': 4, 'is_hot': True, 'rating': 4.9,
        'image_url': 'https://images.unsplash.com/photo-1581092580497-e0d23cbdf1dc?w=800',
    },
    {
        'category': 'measure', 'name': 'Лазерный дальномер Bosch GLM 50-23', 'slug': 'bosch-glm-50-23',
        'brand': 'Bosch', 'short_description': 'Дальномер 50 м, ±2 мм',
        'description': 'Компактный лазерный дальномер для измерений в помещении и на стройке.',
        'features': 'Дальность 50 м\nТочность ±2 мм\nIP65\nПодсветка экрана',
        'price': 40000, 'deposit': 300000,
        'stock': 8, 'is_new': True, 'rating': 4.7,
        'image_url': 'https://images.unsplash.com/photo-1581092446327-9b52bd1570c2?w=800',
    },
    {
        'category': 'measure', 'name': 'Тепловизор Flir C5', 'slug': 'flir-c5',
        'brand': 'Flir', 'short_description': 'Карманный тепловизор 160×120',
        'description': 'Профессиональный тепловизор для проверки утепления, электрики и сантехники.',
        'features': 'Матрица 160×120\nДиапазон -20…+400 °C\nWi-Fi и облако\nЭкран 3.5"',
        'price': 250000, 'deposit': 3000000,
        'stock': 2, 'rating': 4.8,
        'image_url': 'https://images.unsplash.com/photo-1605712916066-77ac2b8e3ce5?w=800',
    },

    # Генераторы и компрессоры
    {
        'category': 'power', 'name': 'Бензогенератор Huter DY6500L', 'slug': 'huter-dy6500l',
        'brand': 'Huter', 'short_description': 'Бензогенератор 5.0 кВт',
        'description': 'Мощный бензогенератор с электростартером для стройки и дачи.',
        'features': 'Мощность 5.0 кВт\nДвигатель 13 л.с.\nЭлектростартер\nБак 22 л',
        'price': 280000, 'deposit': 3000000,
        'stock': 3, 'is_hot': True, 'rating': 4.7,
        'image_url': 'https://images.unsplash.com/photo-1581092446327-9b52bd1570c2?w=800',
    },
    {
        'category': 'power', 'name': 'Компрессор Fubag B2800B/100', 'slug': 'fubag-b2800b-100',
        'brand': 'Fubag', 'short_description': 'Поршневой компрессор 100 л, 2.2 кВт',
        'description': 'Масляный поршневой компрессор для покраски, пневмоинструмента и шиномонтажа.',
        'features': 'Ресивер 100 л\nМощность 2.2 кВт\nПроизводительность 365 л/мин\nДавление 10 бар',
        'price': 200000, 'deposit': 2500000,
        'stock': 4, 'is_new': True, 'rating': 4.8,
        'image_url': 'https://images.unsplash.com/photo-1572297099664-eaeb3a9d31a3?w=800',
    },
    {
        'category': 'power', 'name': 'Удлинитель силовой 25 м, 16А', 'slug': 'extension-25m',
        'brand': 'IEK', 'short_description': 'Кабель ПВС 3×1.5 на катушке',
        'description': 'Силовой удлинитель на катушке с термозащитой для стройплощадки.',
        'features': 'Длина 25 м\nКабель ПВС 3×1.5\nТок 16 А\nТермозащита\n4 розетки',
        'price': 25000, 'deposit': 200000,
        'stock': 25, 'rating': 4.6,
        'image_url': 'https://images.unsplash.com/photo-1558002038-1055907df827?w=800',
    },
]


class Command(BaseCommand):
    help = 'Заполнение БД тестовыми инструментами'

    def handle(self, *args, **options):
        import sys
        cats_by_slug = {}
        cat_count = 0
        for name, slug, icon in CATEGORIES:
            cat, _ = Category.objects.update_or_create(
                slug=slug,
                defaults={'name': name, 'icon': icon},
            )
            cats_by_slug[slug] = cat
            cat_count += 1

        prod_count = 0
        for p in PRODUCTS:
            cat = cats_by_slug.get(p.pop('category'))
            if not cat:
                continue
            Product.objects.update_or_create(
                slug=p['slug'],
                defaults={**p, 'category': cat},
            )
            prod_count += 1

        sys.stdout.buffer.write(f'OK: {cat_count} categories, {prod_count} products\n'.encode('utf-8'))
