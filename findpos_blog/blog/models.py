from django.db import models
from django.contrib.auth.models import User


class Degree(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class Country(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class University(models.Model):
    name = models.CharField(max_length=200, unique=True)

    def __str__(self):
        return self.name


class Field(models.Model):
    name = models.CharField(max_length=200, unique=True)

    def __str__(self):
        return self.name


class Currency(models.Model):
    currency_code = models.CharField(max_length=3, unique=True)
    country = models.CharField(max_length=100)
    us_factor = models.DecimalField(max_digits=15, decimal_places=11, default=0)
    eu_factor = models.DecimalField(max_digits=15, decimal_places=11, default=0)

    def __str__(self):
        return self.currency_code


class Post(models.Model):
    title = models.CharField(max_length=250)
    content = models.TextField(unique=True)
    author = models.ForeignKey(User, on_delete=models.PROTECT)
    university = models.ForeignKey(University, on_delete=models.PROTECT, default=1)
    degree = models.ManyToManyField(Degree, default=1)
    field = models.ForeignKey(Field, on_delete=models.PROTECT, default=1)
    country = models.ForeignKey(Country, on_delete=models.SET_DEFAULT, default=1)
    money = models.IntegerField()
    currency = models.ForeignKey(Currency, on_delete=models.PROTECT, default=1)
    reference = models.TextField()
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    raw_data_id = models.IntegerField(default=0)
    status = models.BooleanField(default=False)

    def __str__(self):
        return self.title

    @property
    def money_in_usd(self):
        return int(self.money * self.currency.us_factor)

    @property
    def money_in_eur(self):
        return int(self.money * self.currency.eu_factor)
