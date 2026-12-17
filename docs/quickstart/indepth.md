# Appronfondissement

Cette page vise à présenter des fonctionnalités complémentaires intégrées à Sinamet.

## Suivi des sources de données

Il est conseillé d'associer les données à une source de données pour pouvoir les retracer. Cela se fait à la création
des Mapper.

```python
mapper = Mapper("Territory", source_ref='nom_source_ref')
```

Cela peut aussi se faire pour une propriété en particulier :

```python
mapper.add("MaPropriete", source_ref='nom_source_ref')
```

## Clés primaires et étrangères

Par défaut, lors du chargement d'un [`Mapper`](../documentation/mapper.md), Sinamet considère les propriétés 
`Code` ou `Name` comme des clés primaires. C'est-à-dire que si un objet avec ce nom ou ce code est présent dans
la base de données, il sera mis à jour lors du chargement du [`Mapper`](../documentation/mapper.md). 
Les nouvelles propriétés seront ajoutées,
mais aucune nouvelle instance de territoire, d'acteur ou de produit ne sera créé.

Pour éviter les ambiguités, il est recommandé d'indiquer explicitement les clés primaires du 
[`Mapper`](../documentation/mapper.md) lors
de l'ajout d'une propriété `Code` ou `Name`. 

```python
mapper.add("Code", "ValeurPropriete", primary_key=True)
```

Il peut aussi être fait usage d'une clé étrangère.

### Clé primaire
Une propriété identifiée comme clé primaire (valable uniquement pour Code ou Name) dans un
[`Mapper`](../documentation/mapper.md) signifie qu'au chargement
du [`Mapper`](../documentation/mapper.md), Sinamet va vérifier si la propiété existe déjà dans la base de donnée. 
Si la propriété existe, l'objet
associé est récupéré et mis à jour avec le mapper. Si non un nouvel objet est créé. Il est possible d’indiquer 
plusieurs clés primaires, il suffit que l’une d’elle pointe vers un objet pour qu’il soit mis à jour. 
Attention, Sinamet ne vérifie pas les clés primaires multiples et contradictoires 
(un seul [`Mapper`](../documentation/mapper.md) avec des clés 
primaires qui pointent vers différents objets). Seul le premier objet trouvé est dans ce cas mis à jour.

### Clé étrangère
Clé étrangère : Sinamet vérifie si un objet est déjà référencé dans la base avec cette clé (uniquement Code ou Name). 
Si oui, le chargement du [`Mapper`](../documentation/mapper.md)
doit mettre à jour cet objet, si non, une erreur SidbNotFoundError est levée.


## Gestion des unités

Sinamet intègre un outil de conversion d'unité, 

via `from sinamet.tools.unitconveter import convert`

::: tools.unitconverter.convert
    options:
        members: no
        show_root_heading: true
        show_root_full_path: false
        heading_level: 3

Sinamet permet la conversion automatique d'une liste de flux vers une unité,
par exemple pour le calcul en tonne d'une liste de flux :

```python
from sinamet import Sidb
from sinamet.tools.profile import Profile
with Sidb.connect() as sidb:
    unit = 't'
    ls = sidb.get_consumptions(sidb.get_actor(code="0"))
    val = Profile.get_value(ls, unit, year=2026)
```

## Construire et manipuler des profils (Profile)

`Profile.get_value(liste_flux, unit, year=2026)`

`Profile.get_profile(liste_flux, unit)`


## Conversion de nomenclature

Sinamet intègre les fonctionnalités pour convertir des produits entre différentes nomenclatures.

Pour exploiter ces fonctionnalités, il faut d'abord charger les informations de conversion avec 
la propriété `ConversionToProduct`.

Cette propriété s'utilise avec le nom de la nomenclature indiquée après `#`, et éventuellement 
une unité de conversion. Par exemple `ConversionToProductName#Materiaux@kg`. La valeur de
propriété peut être soit un produit simple (conversion 1:1), ou un tuple précisant le coefficient
de conversion (par exemple `("Fer", 0.4)`).

Un exemple complet, la :

```python
from sinamet import Sidb, Mapper
# Déclaration de la nomenclature Materiaux
with Sidb.connect() as sidb:
    mapper = Mapper("Product")
    mapper.add("Name", "Fer")
    mapper.add("Nomenclature", "Materiaux")
    mapper.add("ConversionToProductName#Materiaux@kg", ("Fer", 0.4))
    sidb.load(mapper)

# Déclaration de la nomenclature Electromenager
with Sidb.connect() as sidb:
    mapper = Mapper("Product")
    mapper.add("Name", "Machine à laver")
    mapper.add("Nomenclature", "Electromenager")
    mapper.add("ConversionToProductName#Materiaux@kg", ("Fer", 0.4))
    sidb.load(mapper)
```

Une fois les données chargées, plusieurs façons d'exploiter les conversions :

1) Récupérer la liste des produits après conversion
```python
from sinamet import Sidb
with Sidb.connect() as sidb:
    my_product = sidb.get_product(name="Machine à laver", nomenclature="Electromenager")
    my_converted_product = sidb.get_products_conversion(my_product, "Materiaux")
```

2) Réaliser une conversion avec application des coefficients sur une dataframe
```python
from sinamet import Sidb
from sinamet.tools.dataframe import list_to_dataframe, convert_product
from sinamet.tools.profile import Profile

with Sidb.connect() as sidb:
    unit = 't'
    ls = sidb.get_consumptions(sidb.get_actor(code="0"))
    df = list_to_dataframe(ls, unit=unit)
    df2 = convert_product(df, "Materiaux", unit)
    myp = sidb.get_product(name="Fer", nomenclature="Materiaux")
    df2 = df2[df2["#mtobject.product"] == myp]
    val = Profile.get_value(df2, unit, year=2026)

    print(f"Total of {myp.get_name()} = {val} {unit}")
```


## Travailler avec les origines / destinations

[ A venir ]