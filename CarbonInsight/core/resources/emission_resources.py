from import_export import resources, fields
from import_export.widgets import ForeignKeyWidget
from rapidfuzz import fuzz, process

from core.models import Emission, TransportEmission, TransportEmissionReference, UserEnergyEmission, \
    ProductionEnergyEmission


def lookup_pk(queryset, raw_name, name_attr='name', pk_attr='pk', cutoff=75):
    """
    Fuzzy‐match raw_name against the `name_attr` of objects in `queryset`,
     returning the corresponding `pk_attr`, or None if no match ≥ cutoff.

    Args:
        queryset: django.db.models.query.QuerySet
        raw_name: str
        name_attr: str
        pk_attr: str
        cutoff: int
    Returns:
        pk_attr: pk_attr or None
    """
    # Build a map of normalized names → PKs
    reference = {}
    names = []
    for obj in queryset:
        name_val = getattr(obj, name_attr, '')
        key = name_val.lower().strip()
        reference[key] = getattr(obj, pk_attr)
        names.append(key)

    # Normalize input
    key = raw_name.lower().strip()

    # Exact match shortcut
    if key in reference:
        return reference[key]

    # Fuzzy‐match
    match = process.extractOne(key, names, scorer=fuzz.token_sort_ratio)
    if match:
        matched_name, score, _ = match
        if score >= cutoff:
            return reference[matched_name]

    return None

class FuzzyFKWidget(ForeignKeyWidget):
    """
    Class that connects a user input to the actual Emission models, corrects user typo's to ensure sound database.
    """

    def __init__(self, model, name_attr='name', cutoff=75):
        """
        __init__ override that initilizes FuzzyFKWidget instance.

        Args:
            model: UserEnergyEmission or ProductionEnergyEmission or TransportEmission model
            name_attr: str
            cutoff: int
        """

        super().__init__(model, field=name_attr)
        self.name_attr = name_attr
        self.cutoff = cutoff

    def clean(self, value, row=None, *args, **kwargs):
        """
        Cleans and validates the input value by matching it to a model instance.

        Args:
            value: name
            row (dict, optional): The data row being processed
            *args: Additional positional arguments.
            **kwargs: Additional keyword arguments.
        """

        qs = self.model.objects.all()
        pk = lookup_pk(
            queryset=qs,
            raw_name=value,
            name_attr=self.name_attr,
            pk_attr='pk',
            cutoff=self.cutoff
        )
        if pk is None:
            raise ValueError(f"Couldn’t match '{value}' to any reference")
        return self.model.objects.get(pk=pk)

class EmissionResource(resources.ModelResource):
    """
    Facilitates import and export of Emission objects.
    """

    reference = fields.Field(
        column_name='reference',
        attribute='reference',
        widget=FuzzyFKWidget(
            TransportEmissionReference,
            name_attr='name',
            cutoff=20
        ),
    )

    class Meta:
        model = Emission
        exclude = ('id', 'emission_ptr', 'polymorphic_ctype', 'parent_product', 'line_items')
        import_id_fields = () # Always create a new instance

    def before_save_instance(self, instance, row, **kwargs):
        """
        Hook that runs before saving a model instance.

        Args:
            instance: Emission instance
            row (dict): The data row being processed.
            **kwargs: Additional keyword arguments.
        """

        product = kwargs.get('product')
        if product:
            instance.parent_product = product
        super().before_save_instance(instance, row, **kwargs)

class TransportEmissionResource(EmissionResource):
    """
    Facilitates import and export of TransportEmission objects.
    """

    class Meta:
        model = TransportEmission
        exclude = EmissionResource.Meta.exclude
        import_id_fields = EmissionResource.Meta.import_id_fields

class UserEnergyEmissionResource(EmissionResource):
    """
    Facilitates import and export of UserEnergyEmission objects.
    """

    class Meta:
        model = UserEnergyEmission
        exclude = EmissionResource.Meta.exclude
        import_id_fields = EmissionResource.Meta.import_id_fields

class ProductionEnergyEmissionResource(EmissionResource):
    """
    Facilitates import and export of ProductionEnergyEmission objects.
    """

    class Meta:
        model = ProductionEnergyEmission
        exclude = EmissionResource.Meta.exclude
        import_id_fields = EmissionResource.Meta.import_id_fields