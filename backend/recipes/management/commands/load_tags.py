from django.core.management.base import BaseCommand

from recipes.models import Tag


class Command(BaseCommand):
    """Создание стандартных тегов, если их нет."""

    help = 'Создаёт стандартные теги: Завтрак, Обед, Ужин'

    def handle(self, *args, **options):
        tags = [
            ('Завтрак', 'breakfast', '#E26C2D'),
            ('Обед', 'lunch', '#46A51E'),
            ('Ужин', 'dinner', '#68C7D6'),
        ]
        Tag.objects.bulk_create(
            (
                Tag(name=name, slug=slug, color=color)
                for name, slug, color in tags
            ),
            ignore_conflicts=True,
        )

        count = Tag.objects.count()
        message = f'Тегов в базе: {count}'
        self.stdout.write(self.style.SUCCESS(message))
