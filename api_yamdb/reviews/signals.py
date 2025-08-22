from django.db.models import Avg
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from .models import Review


@receiver([post_save, post_delete], sender=Review)
def update_title_rating(sender, instance, **kwargs):
    """
    Сигнал для обновления рейтинга произведения после
    создания, изменения или удаления отзыва.
    """
    title_object = instance.title
    average_rating_data = title_object.reviews.aggregate(Avg('score'))
    average_rating = average_rating_data['score__avg']

    if average_rating is not None:
        title_object.rating = round(average_rating)
    else:
        title_object.rating = None
    title_object.save()
