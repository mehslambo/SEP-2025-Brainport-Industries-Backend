from datetime import datetime, timezone, timedelta
from decimal import Decimal
from io import BytesIO
from typing import TYPE_CHECKING, Tuple, Iterable

from basyx.aas import model
from basyx.aas.adapter.aasx import AASXWriter, DictSupplementaryFileContainer
from basyx.aas.adapter.xml import write_aas_xml_file
from basyx.aas.adapter.json import write_aas_json_file
from basyx.aas.model import DictObjectStore, SubmodelElementCollection, SubmodelElementList, Property, \
    File
from django.urls import reverse

if TYPE_CHECKING:
    from core.models import Product

def product_to_aas(product: 'Product') -> Tuple[str | Iterable[str], DictObjectStore, DictSupplementaryFileContainer]:
    aas_identifier = "https://carboninsight.win.tue.nl/AAS"
    pcf_submodel_identifier = "https://admin-shell.io/idta/SubmodelTemplate/CarbonFootprint/1/0"

    asset_info = model.AssetInformation(
        asset_kind=model.AssetKind.INSTANCE,
        global_asset_id=reverse("product-detail", args=[product.supplier.id, product.id]),
    )

    aas = model.AssetAdministrationShell(asset_information=asset_info, id_=model.Identifier(aas_identifier))

    """
    PCF SUBMODEL
    """

    pcf_submodel = model.Submodel(
        id_short="CarbonFootprint",
        id_=model.Identifier(pcf_submodel_identifier),
        semantic_id=model.ExternalReference(
            (model.Key(
                type_=model.KeyTypes.GLOBAL_REFERENCE,
                value="https://admin-shell.io/idta/SubmodelTemplate/CarbonFootprint/1/0"
            ),)
        ),
    )
    pcf_submodel_reference = model.ModelReference.from_referable(pcf_submodel)

    aas.submodel.add(pcf_submodel_reference)

    pcf_list = SubmodelElementList(
        id_short="ProductCarbonFootprints",
        semantic_id=model.ExternalReference(
            (model.Key(
                type_=model.KeyTypes.GLOBAL_REFERENCE,
                value="https://admin-shell.io/idta/CarbonFootprint/ProductCarbonFootprints/1/0"
            ),)
        ),
        order_relevant=False,
        type_value_list_element=SubmodelElementCollection,
        semantic_id_list_element=model.ExternalReference(
            (model.Key(
                type_=model.KeyTypes.GLOBAL_REFERENCE,
                value="https://admin-shell.io/idta/CarbonFootprint/ProductCarbonFootprint/1/0"
            ),)
        )
    )

    pcf_submodel.submodel_element.add(pcf_list)

    # START OF LOOP
    for emission_trace_child in product.get_emission_trace().children:
        emission_quantity = emission_trace_child.quantity
        emission_trace = emission_trace_child.emission_trace
        pcf_step_collection = SubmodelElementCollection(
            id_short=None,
            semantic_id=model.ExternalReference(
                (model.Key(
                    type_=model.KeyTypes.GLOBAL_REFERENCE,
                    value="https://admin-shell.io/idta/CarbonFootprint/ProductCarbonFootprint/1/0"
                ),)
            )
        )
        pcf_list.value.add(pcf_step_collection)

        pcf_calculation_methods = SubmodelElementList(
            id_short="PcfCalculationMethods",
            semantic_id=model.ExternalReference(
                (model.Key(
                    type_=model.KeyTypes.GLOBAL_REFERENCE,
                    value="https://admin-shell.io/idta/CarbonFootprint/PcfCalculationMethods/1/0"
                ),)
            ),
            order_relevant=False,
            type_value_list_element=Property,
            value_type_list_element=model.datatypes.String,
            semantic_id_list_element=model.ExternalReference(
                (model.Key(
                    type_=model.KeyTypes.GLOBAL_REFERENCE,
                    value="0173-1#02-ABG854#003"
                ),)
            ),
        )

        pcf_step_collection.value.add(pcf_calculation_methods)

        pcf_calculation_method = Property(
            id_short=None,
            semantic_id=model.ExternalReference(
                (model.Key(
                    type_=model.KeyTypes.GLOBAL_REFERENCE,
                    value="0173-1#02-ABG854#003"
                ),)
            ),
            value_type=model.datatypes.String
        )
        # TODO: Implement properly by asking the user what methodology was used
        pcf_calculation_method.value = "IEC 63372"
        pcf_calculation_method.value_id = model.ExternalReference(
            (model.Key(
                type_=model.KeyTypes.GLOBAL_REFERENCE,
                value="0173-1#07-ACC019#001"
            ),)
        )

        pcf_calculation_methods.value.add(pcf_calculation_method)

        pcf_co_2_eq = Property(
            id_short="PcfCO2eq",
            semantic_id=model.ExternalReference(
                (model.Key(
                    type_=model.KeyTypes.GLOBAL_REFERENCE,
                    value="0173-1#02-ABG855#003"
                ),)
            ),
            value_type=model.datatypes.Decimal
        )

        pcf_step_collection.value.add(pcf_co_2_eq)
        pcf_co_2_eq.value = Decimal(emission_quantity * emission_trace.total)

        reference_impact_unit_for_calculation = Property(
            id_short="ReferenceImpactUnitForCalculation",
            semantic_id=model.ExternalReference(
                (model.Key(
                    type_=model.KeyTypes.GLOBAL_REFERENCE,
                    value="0173-1#02-ABG856#003"
                ),)
            ),
            value_type=model.datatypes.String
        )
        pcf_step_collection.value.add(reference_impact_unit_for_calculation)

        # Allowed values: g/kg/t/ml/l/cbm/qm/piece/kWh
        # TODO: Implement properly by checking the units of the emission trace
        reference_impact_unit_for_calculation.value = "piece"
        reference_impact_unit_for_calculation.value_id = model.ExternalReference(
            (model.Key(
                type_=model.KeyTypes.GLOBAL_REFERENCE,
                value="0173-1#07-ABZ603#003",
            ),)
        )

        quantity_of_measure_for_calculation = Property(
            id_short="QuantityOfMeasureForCalculation",
            semantic_id=model.ExternalReference(
                (model.Key(
                    type_=model.KeyTypes.GLOBAL_REFERENCE,
                    value="0173-1#02-ABG857#003"
                ),)
            ),
            value_type=model.datatypes.Double
        )
        pcf_step_collection.value.add(quantity_of_measure_for_calculation)
        quantity_of_measure_for_calculation.value = emission_quantity

        life_cycle_phases = SubmodelElementList(
            id_short="LifeCyclePhases",
            semantic_id=model.ExternalReference(
                (model.Key(
                    type_=model.KeyTypes.GLOBAL_REFERENCE,
                    value="https://admin-shell.io/idta/CarbonFootprint/LifeCyclePhases/1/0"
                ),)
            ),
            order_relevant=False,
            type_value_list_element=Property,
            value_type_list_element=model.datatypes.String,
            semantic_id_list_element=model.ExternalReference(
                (model.Key(
                    type_=model.KeyTypes.GLOBAL_REFERENCE,
                    value="0173-1#02-ABG858#003"
                ),)
            )
        )
        pcf_step_collection.value.add(life_cycle_phases)

        for emission_trace_lc_phase in emission_trace.emissions_subtotal:
            life_cycle_phase = Property(
                id_short=None,
                semantic_id=model.ExternalReference(
                    (model.Key(
                        type_=model.KeyTypes.GLOBAL_REFERENCE,
                        value="0173-1#02-ABG858#003"
                    ),)
                ),
                value_type=model.datatypes.String
            )
            life_cycle_phases.value.add(life_cycle_phase)
            life_cycle_phase.value = emission_trace_lc_phase.get_aas_value()
            life_cycle_phase.value_id = model.ExternalReference(
                (model.Key(
                    type_=model.KeyTypes.GLOBAL_REFERENCE,
                    value=emission_trace_lc_phase.get_aas_value_id()
                ),)
            )

        explanatory_statement = File(
            id_short="ExplanatoryStatement",
            semantic_id=model.ExternalReference(
                (model.Key(
                    type_=model.KeyTypes.GLOBAL_REFERENCE,
                    value="https://admin-shell.io/idta/CarbonFootprint/ExplanatoryStatement/1/0"
                ),)
            ),
            content_type="application/pdf"
        )
        pcf_step_collection.value.add(explanatory_statement)
        #explanatory_statement.value = "https://carboninsight.win.tue.nl/ExplanatoryStatement.pdf"

        goods_handover_address = SubmodelElementCollection(
            id_short="GoodsHandoverAddress",
            semantic_id=model.ExternalReference(
                (model.Key(
                    type_=model.KeyTypes.GLOBAL_REFERENCE,
                    value="https://admin-shell.io/zvei/nameplate/1/0/ContactInformations/AddressInformation"
                ),)
            ),
            supplemental_semantic_id=[
                model.ExternalReference(
                    (model.Key(
                        type_=model.KeyTypes.GLOBAL_REFERENCE,
                        value="https://admin-shell.io/smt-dropin/smt-dropin-use/1/0"
                    ),)
                ),
                model.ExternalReference(
                    (model.Key(
                        type_=model.KeyTypes.GLOBAL_REFERENCE,
                        value="0112/2///61360_7#AAS002#001"
                    ),)
                ),
                model.ExternalReference(
                    (model.Key(
                        type_=model.KeyTypes.GLOBAL_REFERENCE,
                        value="0173-1#02-AAQ837#008"
                    ),)
                )
            ]
        )
        pcf_step_collection.value.add(goods_handover_address)

        publication_date = Property(
            id_short="PublicationDate",
            semantic_id=model.ExternalReference(
                (model.Key(
                    type_=model.KeyTypes.GLOBAL_REFERENCE,
                    value="https://admin-shell.io/idta/CarbonFootprint/PublicationDate/1/0"
                ),)
            ),
            value_type=model.datatypes.DateTime
        )
        pcf_step_collection.value.add(publication_date)
        publication_date.value = datetime.now()

        expiration_date = Property(
            id_short="ExpirationDate",
            semantic_id=model.ExternalReference(
                (model.Key(
                    type_=model.KeyTypes.GLOBAL_REFERENCE,
                    value="https://admin-shell.io/idta/CarbonFootprint/ExpirationDate/1/0"
                ),)
            ),
            value_type=model.datatypes.DateTime
        )
        pcf_step_collection.value.add(expiration_date)
        expiration_date.value = datetime.now() + timedelta(days=365)

    """
    PACKAGING
    """

    aas_ids = [aas_identifier]
    object_store = DictObjectStore([aas, pcf_submodel])
    file_store = DictSupplementaryFileContainer()  # empty, since no File objects

    return aas_ids, object_store, file_store


def product_to_aas_aasx(product: 'Product') -> BytesIO:
    aas_ids, object_store, file_store = product_to_aas(product)

    bytes_io = BytesIO()
    with AASXWriter(bytes_io) as writer:
        writer.write_aas(
            aas_ids=aas_ids,
            object_store=object_store,
            file_store=file_store
        )

    # rewind the buffer so the caller can read from the start
    bytes_io.seek(0)
    return bytes_io

def product_to_aas_xml(product: 'Product') -> BytesIO:
    aas_ids, object_store, file_store = product_to_aas(product)

    bytes_io = BytesIO()
    write_aas_xml_file(bytes_io, object_store)

    # rewind the buffer so the caller can read from the start
    bytes_io.seek(0)
    return bytes_io

def product_to_aas_json(product: 'Product') -> BytesIO:
    aas_ids, object_store, file_store = product_to_aas(product)

    bytes_io = BytesIO()
    write_aas_json_file(bytes_io, object_store)

    # rewind the buffer so the caller can read from the start
    bytes_io.seek(0)
    return bytes_io
