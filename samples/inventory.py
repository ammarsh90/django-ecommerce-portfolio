"""Adapted from shop/orders.py. Runs inside the atomic checkout transaction."""

from django.core.exceptions import ValidationError

from .models import Line, Product


def reserve_line(product_id, quantity):
    # JSON true is a Python bool, which would pass isinstance(value, int).
    if type(quantity) is not int or not 1 <= quantity <= 99:
        raise ValidationError("invalid")

    product = (
        Product.objects.select_for_update()
        .filter(pk=product_id, active=True, category__active=True)
        .first()
    )
    if not product or product.amount <= 0 or product.stock < quantity:
        raise ValidationError("stock")

    product.stock -= quantity
    product.save(update_fields=["stock"])

    # Keep the title and unit price that applied at checkout.
    return Line(
        product=product,
        title=f"{product.code} · {product.name}",
        quantity=quantity,
        price=product.amount,
    )
