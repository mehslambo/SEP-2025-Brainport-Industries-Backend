import reversion

from .bom_product import BoMProduct
from .bom_product_line_item import BoMProductLineItem
from .carbon_emission import CarbonEmission
from .company import Company
from .company_membership import CompanyMembership
from .energy_source import EnergySource
from .file_format import FileFormat
from .manufacturing_carbon_emission import ManufacturingCarbonEmission
from .manufacturing_carbon_emission_reference import ManufacturingCarbonEmissionReference
from .material_reference import MaterialReference
from .modifier_type import ModifierType
from .product import Product
from .product_sharing_request import ProductSharingRequest
from .product_sharing_request_status import ProductSharingRequestStatus
from .self_estimated_product import SelfEstimatedProduct
from .transport_carbon_emission import TransportCarbonEmission
from .transport_mode import TransportMode
from .user import User

reversion.register(BoMProduct)
reversion.register(BoMProductLineItem)
reversion.register(CarbonEmission)
reversion.register(Company)
reversion.register(CompanyMembership)
reversion.register(ManufacturingCarbonEmission)
reversion.register(MaterialReference)
reversion.register(Product)
reversion.register(ProductSharingRequest)
reversion.register(SelfEstimatedProduct)
reversion.register(TransportCarbonEmission)
