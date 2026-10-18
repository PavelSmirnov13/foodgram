import csv

from django.core.management.base import BaseCommand

from recipes.models import Ingredient


class Command(BaseCommand):
    """Загрузка ингредиентов из CSV-файла."""

    help = 'Загружает ингредиенты из файла data/ingredients.csv'

    def handle(self, *args, **options):
        file_path = '/app/data/ingredients.csv'

        with open(file_path, encoding='utf-8') as file:
            reader = csv.reader(file)
            ingredients = []
            for row in reader:
                if len(row) >= 2:
                    ingredients.append(
                        Ingredient(
                            name=row[0].strip(),
                            measurement_unit=row[1].strip(),
                        )
                    )

        Ingredient.objects.bulk_create(
            ingredients, ignore_conflicts=True
        )

        self.stdout.write(
            self.style.SUCCESS(
                f'Загружено ингредиентов: {len(ingredients)}'
            )
        )
