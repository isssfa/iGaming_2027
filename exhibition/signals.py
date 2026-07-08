from django.db.models.signals import post_delete, post_save, pre_save
from django.dispatch import receiver

from .models import ExhibitionTier, Exhibitor


def _update_tier_total_sold(tier_id):
    if not tier_id:
        return
    try:
        tier = ExhibitionTier.objects.get(pk=tier_id)
    except ExhibitionTier.DoesNotExist:
        return
    tier.total_sold = tier.exhibitors.count()
    tier.save(update_fields=['total_sold'])


@receiver(pre_save, sender=Exhibitor)
def store_previous_exhibition_tier(sender, instance, **kwargs):
    if instance.pk:
        instance._previous_exhibition_tier_id = (
            Exhibitor.objects.filter(pk=instance.pk)
            .values_list('exhibition_tier_id', flat=True)
            .first()
        )
    else:
        instance._previous_exhibition_tier_id = None


@receiver(post_save, sender=Exhibitor)
def update_exhibition_tier_total_sold_on_save(sender, instance, **kwargs):
    tier_ids = {instance.exhibition_tier_id}
    previous_tier_id = getattr(instance, '_previous_exhibition_tier_id', None)
    if previous_tier_id:
        tier_ids.add(previous_tier_id)
    for tier_id in tier_ids:
        _update_tier_total_sold(tier_id)


@receiver(post_delete, sender=Exhibitor)
def update_exhibition_tier_total_sold_on_delete(sender, instance, **kwargs):
    _update_tier_total_sold(instance.exhibition_tier_id)
