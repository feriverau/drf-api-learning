from django.core.cache import cache
from django.db import transaction
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from api.models import Order, OrderItem, Product


def _clear_order_cache():
    transaction.on_commit(lambda: cache.delete_pattern("*order_list*"))


@receiver([post_save, post_delete], sender=Product)
def invalidate_product_cache(sender, instance, **kwargs):
    print("Clearing product cache")
    cache.delete_pattern("*product_list*")
    _clear_order_cache()


@receiver([post_save, post_delete], sender=Order)
@receiver([post_save, post_delete], sender=OrderItem)
def invalidate_order_cache(sender, instance, **kwargs):
    _clear_order_cache()
