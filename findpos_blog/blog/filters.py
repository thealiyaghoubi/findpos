# filters.py
import django_filters
from .models import Post, University, Field, Degree, Country
from django_property_filter import PropertyNumberFilter, PropertyFilterSet


class PostMoneyFilter(PropertyFilterSet):
    usd_min = PropertyNumberFilter(field_name='money_in_usd', lookup_expr='gte')
    usd_max = PropertyNumberFilter(field_name='money_in_usd', lookup_expr='lt')
    eur_min = PropertyNumberFilter(field_name='money_in_eur', lookup_expr='gte')
    eur_max = PropertyNumberFilter(field_name='money_in_eur', lookup_expr='lt')
    university = django_filters.ModelChoiceFilter(queryset=University.objects.all())
    field = django_filters.ModelChoiceFilter(queryset=Field.objects.all())
    degree = django_filters.ModelChoiceFilter(queryset=Degree.objects.all())
    country = django_filters.ModelChoiceFilter(queryset=Country.objects.all())

    class Meta:
        model = Post
        fields = ['university', 'country', 'field', 'degree', 'usd_min', 'usd_max', 'eur_min', 'eur_max']
