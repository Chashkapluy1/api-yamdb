from django.apps import AppConfig


class ReviewsConfig(AppConfig):
    name = 'reviews'
    verbose_name = 'Отзывы, комментарии и произведения'

    def ready(self):
        import reviews.signals  # noqa: F401
