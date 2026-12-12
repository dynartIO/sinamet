from sqlalchemy.schema import ForeignKey
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column

from .mtobject import MTObject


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
