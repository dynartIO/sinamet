import pandas as pd
from datetime import timedelta
from typing import TYPE_CHECKING
from collections.abc import Iterable

from sinamet.tools.unitconverter import convert

if TYPE_CHECKING:
    from sinamet.mtobjects import MTQuantifiable


def list_to_dataframe(list_mtobject, unit=None, per_day = True, uniterror="raise"):
    if len(list_mtobject) == 0:
        return pd.DataFrame()
    typobj = list_mtobject[0].__class__.__name__.lower()

    if typobj not in ["pathflow", "gateflow", "stock", "territory", "actor"]:
        raise TypeError("Unknown list object type : %s" % typobj)

    df = pd.DataFrame.from_dict({'mtobject': list_mtobject})

    if (unit is None) and (uniterror=="none"):
        return df

    if typobj in ["pathflow", "gateflow"]:
        df = dfbuild_timeperiod(df)

    if typobj in ["pathflow", "gateflow", "stock"]:
        if type(unit) is not list:
            unit = [unit]
        for myunit in unit:
            if myunit == 'x':
                df[myunit] = 1
            else:
                df[myunit] = df['mtobject'].apply(lambda v: v.get_quantity(myunit, if_error=uniterror))
                if per_day:
                    try:
                        df[myunit + "_per_day"] = df[myunit] / df['nb_days']
                    except TypeError as e:
                        if uniterror == "none":
                            pass
                        else:
                            raise TypeError(str(e) + " : You should maybe set 'per_day' to False")
                    except KeyError as e:
                        if uniterror == "none":
                            pass
                        else:
                            raise e
    return df

def convert_product(flows: Iterable[MTQuantifiable] | pd.DataFrame, nomenclature, unit):
    """
    Convertit une liste ou dataframe de flux vers une autre nomenclature (renvoie une DataFrame)
    """
    if type(flows) is list:
        if len(flows) == 0:
            return 0.0
        _df = list_to_dataframe(flows, unit)
    elif flows.__class__.__name__ == "DataFrame":
        if len(flows.index) == 0:
            return 0.0
        _df = flows
    else:
        raise TypeError("Unknown type : " + str(type(flows)))
    
    mydf = _df.copy()
    """for row in mydf.to_dict('records')[:3]:
        print(row["mtobject"].product)
    print("-------------------")"""
    mydf["mtobject.product_conversion"] = mydf['mtobject'].apply(lambda v: v.product.get_product_conversion_list(nomenclature))
    receptacle = []
    if not isinstance(unit, list):
        unit = [unit]

    for row in mydf.to_dict('records'):
        has_conversion = False
        for conversion in row["mtobject.product_conversion"]:
            copyrow = row.copy()
            conversion_unit = conversion[2]


            myval = copyrow["mtobject"].get_quantity(conversion_unit, if_error="none")
            if myval is None:
                continue

            copyrow["#mtobject.product"] = conversion[0]
            coefficient_dict = conversion[0].get_coefficient_dict()
            for u in unit:
                #print(copyrow)
                copyrow[f"#quantity::{u}"] = convert(myval*conversion[1], conversion_unit, u, coefficients=coefficient_dict)
                copyrow[f"#quantity/day::{u}"] = convert(myval * conversion[1]/copyrow["#nb_days"], conversion_unit, u, coefficients=coefficient_dict)

            del copyrow["mtobject.product_conversion"]
            for u in unit:
                if u in copyrow:
                    del copyrow[u]
                if u + "_per_day" in copyrow:
                    del copyrow[u + "_per_day"]

            receptacle.append(copyrow)
            has_conversion = True
        if not has_conversion:
            raise ValueError(f"Unable to convert product {row['mtobject']} to nomenclature '{nomenclature}' with unit='{unit}'")
    return pd.DataFrame(receptacle)

def dfbuild_timeperiod(df):
    # LIST FLOWS = DATE START + END INCLUES
    # DATAFRAME = START INCLUE, END EXCLUE
    df['#date_start']= df['mtobject'].apply(lambda v: date_point_flow_manage(v, "start"))
    df['#date_end'] = df['mtobject'].apply(lambda v: date_point_flow_manage(v, "end"))
    df['#nb_days_timedelta'] = df['#date_end'] - df['#date_start']
    df['#nb_days'] = df['#nb_days_timedelta'].apply(lambda v: v.days)

    # To remove later (here for compatibility)
    df['date_start'] = df['#date_start']
    df['date_end'] = df['#date_end']
    df['nb_days_timedelta'] = df['#nb_days_timedelta']
    df['nb_days'] = df['#nb_days']

    return df

def date_point_flow_manage(mtqobject, dir):
    if mtqobject.date_point is not None:
        dst = mtqobject.date_point
        den = mtqobject.date_point + timedelta(days=1)
    else:
        dst = mtqobject.date_start
        den = mtqobject.date_end + timedelta(days=1)
    if dir == "start":
        return dst
    elif dir == "end":
        return den