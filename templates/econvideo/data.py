"""Helpers to turn downloaded data into the 'items' and 'data' parts of spec.json.

  python3 data.py imf   <imf_datamapper.json> <INDICATOR> <first> <last> <group|ALL> [scale] > part.json
  python3 data.py wb    <worldbank.json>                 <first> <last> <group|ALL> [scale] > part.json

<group> is ALL (every country, no regions) or a name from GROUPS below, or a comma list of ISO3 codes.
[scale] multiplies every value (e.g. 0.001 to turn millions into billions). Default 1.
Output keeps every country that is in the top 11 in any year, with short names, flags and colours.
"""
import json, sys
import pycountry

SHORT = {'USA': 'USA', 'GBR': 'UK', 'KOR': 'South Korea', 'PRK': 'North Korea', 'RUS': 'Russia', 'IRN': 'Iran',
         'VNM': 'Vietnam', 'TWN': 'Taiwan', 'HKG': 'Hong Kong', 'MAC': 'Macao', 'CHN': 'China', 'LAO': 'Laos',
         'SYR': 'Syria', 'TUR': 'Turkey', 'CZE': 'Czechia', 'BOL': 'Bolivia', 'VEN': 'Venezuela', 'TZA': 'Tanzania',
         'COD': 'DR Congo', 'COG': 'Congo', 'CIV': 'Ivory Coast', 'ARE': 'UAE', 'SAU': 'Saudi Arabia',
         'MDA': 'Moldova', 'BRN': 'Brunei', 'PSE': 'Palestine', 'KGZ': 'Kyrgyzstan', 'FSM': 'Micronesia',
         'NLD': 'Netherlands', 'LKA': 'Sri Lanka', 'MMR': 'Myanmar', 'EGY': 'Egypt', 'PHL': 'Philippines'}

GROUPS = {
    'SOUTH_ASIA': ['AFG', 'BGD', 'BTN', 'IND', 'MDV', 'NPL', 'PAK', 'LKA'],
    'GCC': ['SAU', 'ARE', 'QAT', 'KWT', 'OMN', 'BHR'],
    'MIDDLE_EAST': ['SAU', 'ARE', 'QAT', 'KWT', 'OMN', 'BHR', 'IRN', 'IRQ', 'ISR', 'JOR', 'LBN', 'SYR', 'YEM', 'TUR', 'EGY'],
    'ASIA': ['CHN', 'JPN', 'IND', 'KOR', 'IDN', 'TWN', 'THA', 'SGP', 'MYS', 'PHL', 'VNM', 'BGD', 'PAK', 'HKG', 'MAC',
             'LKA', 'MMR', 'KHM', 'LAO', 'NPL', 'MNG', 'BRN', 'BTN', 'MDV', 'AFG', 'TLS', 'KAZ', 'UZB', 'SAU', 'ARE',
             'QAT', 'KWT', 'OMN', 'BHR', 'IRN', 'IRQ', 'ISR', 'TUR'],
    'EUROPE': ['DEU', 'GBR', 'FRA', 'ITA', 'ESP', 'NLD', 'CHE', 'POL', 'BEL', 'SWE', 'IRL', 'AUT', 'NOR', 'DNK', 'FIN',
               'PRT', 'CZE', 'GRC', 'ROU', 'HUN', 'RUS', 'UKR', 'TUR'],
    'AFRICA': ['NGA', 'ZAF', 'EGY', 'DZA', 'MAR', 'KEN', 'ETH', 'AGO', 'GHA', 'TZA', 'CIV', 'COD', 'CMR', 'UGA', 'TUN',
               'LBY', 'SDN', 'ZMB', 'SEN', 'ZWE'],
    'LATIN_AMERICA': ['BRA', 'MEX', 'ARG', 'COL', 'CHL', 'PER', 'VEN', 'ECU', 'DOM', 'GTM', 'CRI', 'PAN', 'URY', 'BOL',
                      'CUB', 'PRY', 'HND', 'SLV'],
}
PALETTE = ['#F5C518', '#E5484D', '#F9A8D4', '#F7923A', '#A78BFA', '#2DD4BF', '#A3E635', '#4ADE80', '#E879F9',
           '#D97757', '#D6B98C', '#FF8F6B', '#CBD5E1', '#FDA4AF', '#FCD34D', '#86EFAC', '#F0ABFC', '#FDBA74',
           '#C4B5FD', '#5EEAD4']
FIXED = {'USA': '#F5C518', 'CHN': '#E5484D', 'JPN': '#F9A8D4', 'DEU': '#F7923A', 'GBR': '#A78BFA', 'FRA': '#2DD4BF',
         'IND': '#A3E635', 'ITA': '#4ADE80', 'BRA': '#E879F9', 'CAN': '#D97757', 'LKA': '#FCD34D'}


def iso2(iso3):
    if iso3 == 'XKX':
        return 'XK'
    c = pycountry.countries.get(alpha_3=iso3)
    return c.alpha_2 if c else None


def name(iso3, fallback=None):
    if iso3 in SHORT:
        return SHORT[iso3]
    c = pycountry.countries.get(alpha_3=iso3)
    if c is None:
        return fallback or iso3
    return getattr(c, 'common_name', None) or c.name


def finish(series, first, last, group, scale):
    years = [str(y) for y in range(first, last + 1)]
    if group == 'ALL':
        keys = [k for k in series if iso2(k)]
    elif group in GROUPS:
        keys = GROUPS[group]
    else:
        keys = group.split(',')
    keys = [k for k in keys if k in series]
    keep = set()
    for y in years:
        ranked = sorted([k for k in keys if series[k].get(y) is not None], key=lambda k: -series[k][y])
        keep |= set(ranked[:11])
    items, data = {}, {}
    free = [c for c in PALETTE if c not in FIXED.values()]
    for i, k in enumerate(sorted(keep)):
        items[k] = {'name': name(k), 'flag': iso2(k), 'color': FIXED.get(k, free[i % len(free)])}
        data[k] = {y: round(series[k][y] * scale, 4) for y in years if series[k].get(y) is not None}
    missing = {k: [y for y in years if y not in data[k]] for k in data}
    missing = {k: v for k, v in missing.items() if v}
    return {'items': items, 'data': data, 'missing_years': missing}


if __name__ == '__main__':
    src, path = sys.argv[1], sys.argv[2]
    raw = json.load(open(path))
    if 'rawHtml' in raw:                      # saved Firecrawl scrape result
        raw = json.loads(raw['rawHtml'][raw['rawHtml'].index('{'):raw['rawHtml'].rindex('}') + 1]) \
            if src == 'imf' else json.loads(raw['rawHtml'][raw['rawHtml'].index('['):raw['rawHtml'].rindex(']') + 1])
    if src == 'imf':
        ind, first, last, group = sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
        scale = float(sys.argv[7]) if len(sys.argv) > 7 else 1
        series = {k: {y: v for y, v in d.items() if v is not None} for k, d in raw['values'][ind].items()}
    else:
        first, last, group = int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
        scale = float(sys.argv[6]) if len(sys.argv) > 6 else 1
        rows = raw[1] if isinstance(raw, list) and len(raw) > 1 else raw
        series = {}
        for r in rows:
            k = r.get('countryiso3code')
            if k and r.get('value') is not None:
                series.setdefault(k, {})[r['date']] = float(r['value'])
    print(json.dumps(finish(series, first, last, group, scale), indent=1))
