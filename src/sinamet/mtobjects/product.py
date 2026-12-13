from sqlalchemy.schema import ForeignKey
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column

from .mtobject import MTObject
from sinamet.tools.unitconverter import get_unit_coeff


class Product(MTObject):
    """Table produit."""
    __tablename__ = 'product'

    id: Mapped[int] = mapped_column(ForeignKey('mtobject.id', ondelete='CASCADE'),
                                    primary_key=True)

    __mapper_args__ = {
        'polymorphic_identity': __tablename__,
    }

    def __str__(self) -> str:
        code = self.get_code() or 'No code'
        name = self.get_name() or 'No name'
        nomenclature = self.get_property('Nomenclature') or 'No nomenclature'
        return f'<Product-{self.id}: {nomenclature}({code})-{name}>'

    def get_product_conversion_list(self, target_nomenclature):
        """
        Retourne une liste de tuple (Product, coefficient, unité) des conversions d'un produit dans une nomenclature
        Args:
            target_nomenclature: Le nom de la nomenclature cible

        Returns: La liste de tuples

        """
        plist = self.get_properties_gen("ConversionToProduct", return_type="property")
        psum = []
        for p in plist:
            lsp = p.value_mtobject.get_properties('Nomenclature', return_type="value")
            if len(lsp)!=1:
                raise ValueError("Product {p} has several nomenclature, this is not yet compatible with sinamet")
            if lsp[0] == target_nomenclature:
                if not p.value_literal:
                    psum.append((p.value_mtobject, 1, p.name_b))
                else:
                    psum.append((p.value_mtobject, float(p.value_literal), p.name_b))
        return psum

    def get_coefficient_dict(self):
        lst_coeff_attr = self.get_properties("Coefficient",
                                                return_type="property")
        if not lst_coeff_attr:
            return {}

        conversion_dict = {}
        for coeff_attr in lst_coeff_attr:
            _coeff = coeff_attr.name_b
            (_unit1, _unit2) = _coeff.split("/")
            # Correction des coefficients (parce qu'on peut avoir kWh / Euros)
            (standard_unit1, coeff_unit1) = get_unit_coeff(_unit1)
            (standard_unit2, coeff_unit2) = get_unit_coeff(_unit2)
            conversion_dict[standard_unit1 + "/" + standard_unit2] = (coeff_attr.get_value()
                                                                      * float(coeff_unit1) / coeff_unit2)

        return conversion_dict
