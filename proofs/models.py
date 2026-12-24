from django.db import models


class Order(models.Model):
    reference = models.CharField(max_length=64, unique=True)


class Receipt(models.Model):
    # Independent record so a cascading delete cannot explain a missing row.
    order_reference = models.CharField(max_length=64, unique=True)
