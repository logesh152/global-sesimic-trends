"""Normalise the USGS `place` suffix into a country name.

USGS `place` looks like "35 km NNE of Anchorage, Alaska" or
"Fiji region". The part after the last comma is a region label, not
always a country (states, ridges, seas). This module maps the labels we
can identify to a country and leaves oceanic features as None.
"""

import re

US_STATES = {
    "alabama", "alaska", "arizona", "arkansas", "california", "colorado",
    "connecticut", "delaware", "florida", "georgia", "hawaii", "idaho",
    "illinois", "indiana", "iowa", "kansas", "kentucky", "louisiana",
    "maine", "maryland", "massachusetts", "michigan", "minnesota",
    "mississippi", "missouri", "montana", "nebraska", "nevada",
    "new hampshire", "new jersey", "new mexico", "new york",
    "north carolina", "north dakota", "ohio", "oklahoma", "oregon",
    "pennsylvania", "rhode island", "south carolina", "south dakota",
    "tennessee", "texas", "utah", "vermont", "virginia", "washington",
    "west virginia", "wisconsin", "wyoming",
    "district of columbia", "puerto rico", "guam", "american samoa",
    "u.s. virgin islands", "virgin islands", "northern mariana islands",
}

US_ABBREVIATIONS = {
    "al", "ak", "az", "ar", "ca", "co", "ct", "de", "fl", "ga", "hi",
    "id", "il", "in", "ia", "ks", "ky", "la", "me", "md", "ma", "mi",
    "mn", "ms", "mo", "mt", "ne", "nv", "nh", "nj", "nm", "ny", "nc",
    "nd", "oh", "ok", "or", "pa", "ri", "sc", "sd", "tn", "tx", "ut",
    "vt", "va", "wa", "wv", "wi", "wy", "dc", "pr", "vi", "gu", "mp",
}

COUNTRY_ABBREVIATIONS = {
    "mx": "Mexico",
    "bz": "Belize",
    "gt": "Guatemala",
    "hn": "Honduras",
    "sv": "El Salvador",
    "ni": "Nicaragua",
    "cr": "Costa Rica",
    "pa": "Panama",
    "co": "Colombia",
    "ve": "Venezuela",
    "ec": "Ecuador",
    "pe": "Peru",
    "cl": "Chile",
    "ar": "Argentina",
    "bo": "Bolivia",
    "py": "Paraguay",
    "uy": "Uruguay",
    "br": "Brazil",
    "do": "Dominican Republic",
    "ht": "Haiti",
    "jm": "Jamaica",
    "cu": "Cuba",
    "tt": "Trinidad and Tobago",
    "id": "Indonesia",
    "ph": "Philippines",
    "pg": "Papua New Guinea",
    "nz": "New Zealand",
    "au": "Australia",
    "fj": "Fiji",
    "to": "Tonga",
    "vu": "Vanuatu",
    "sb": "Solomon Islands",
    "jp": "Japan",
    "tw": "Taiwan",
    "cn": "China",
    "ru": "Russia",
    "in": "India",
    "ir": "Iran",
    "tr": "Turkey",
    "gr": "Greece",
    "it": "Italy",
    "es": "Spain",
    "pt": "Portugal",
    "is": "Iceland",
    "no": "Norway",
}

# Directional words that wrap a region label, e.g. "western Texas",
# "off the coast of Oregon", "north of Svalbard".
_DIRECTION = re.compile(
    r"^(near|off|coast of|off the coast of|south of|north of|east of|west of|"
    r"southeast of|southwest of|northeast of|northwest of|"
    r"western|eastern|northern|southern|central|"
    r"west|east|north|south|southeast|southwest|northeast|northwest|"
    r"south-central|north-central)\s+(the\s+)?"
)

# Common names whose official pycountry spelling is different.
ALIASES = {
    "russia": "Russia",
    "turkey": "Turkey",
    "iran": "Iran",
    "taiwan": "Taiwan",
    "timor leste": "Timor-Leste",
    "east timor": "Timor-Leste",
    "bolivia": "Bolivia",
    "venezuela": "Venezuela",
    "tanzania": "Tanzania",
    "cape verde": "Cabo Verde",
    "czech republic": "Czechia",
    "south korea": "South Korea",
    "north korea": "North Korea",
    "laos": "Laos",
    "vietnam": "Vietnam",
    "syria": "Syria",
    "moldova": "Moldova",
    "macedonia": "North Macedonia",
    "ivory coast": "Cote d'Ivoire",
    "cote d'ivoire": "Cote d'Ivoire",
    "democratic republic of the congo": "DR Congo",
    "dr congo": "DR Congo",
    "republic of the congo": "Congo",
    "congo": "Congo",
    "myanmar": "Myanmar",
    "burma": "Myanmar",
    "swaziland": "Eswatini",
    "micronesia": "Micronesia",
    "u.s. virgin islands": "United States",
    "virgin islands": "United States",
    "puerto rico": "United States",
    "guam": "United States",
    "american samoa": "United States",
    "northern mariana islands": "United States",
}

# Country names that appear in USGS labels, plus the aliases above.
COUNTRIES = {
    "Afghanistan", "Albania", "Algeria", "Angola", "Antigua and Barbuda", "Argentina", "Armenia",
    "Australia", "Austria", "Azerbaijan", "Bahamas", "Bahrain", "Bangladesh",
    "Barbados", "Belarus", "Belgium", "Belize", "Benin", "Bhutan",
    "Bolivia", "Bosnia and Herzegovina", "Botswana", "Brazil", "Brunei",
    "Bulgaria", "Burkina Faso", "Burundi", "Cambodia", "Cameroon", "Canada",
    "Cabo Verde", "Central African Republic", "Chad", "Chile", "China",
    "Colombia", "Comoros", "Congo", "Costa Rica", "Cote d'Ivoire", "Croatia",
    "Cuba", "Cyprus", "Czechia", "DR Congo", "Denmark", "Djibouti",
    "Dominica", "Dominican Republic", "Ecuador", "Egypt", "El Salvador",
    "Equatorial Guinea", "Eritrea", "Estonia", "Eswatini", "Ethiopia",
    "Fiji", "Finland", "France", "Gabon", "Gambia", "Georgia", "Germany",
    "Ghana", "Greece", "Grenada", "Guatemala", "Guinea", "Guinea-Bissau",
    "Guyana", "Haiti", "Honduras", "Hungary", "Iceland", "India", "Indonesia",
    "Iran", "Iraq", "Ireland", "Israel", "Italy", "Jamaica", "Japan",
    "Jordan", "Kazakhstan", "Kenya", "Kiribati", "Kosovo", "Kuwait",
    "Kyrgyzstan", "Laos", "Latvia", "Lebanon", "Lesotho", "Liberia",
    "Libya", "Lithuania", "Luxembourg", "Madagascar", "Malawi", "Malaysia",
    "Maldives", "Mali", "Malta", "Marshall Islands", "Mauritania",
    "Mauritius", "Mexico", "Micronesia", "Moldova", "Monaco", "Mongolia",
    "Montenegro", "Morocco", "Mozambique", "Myanmar", "Namibia", "Nauru",
    "Nepal", "Netherlands", "New Zealand", "Nicaragua", "Niger", "Nigeria",
    "North Korea", "North Macedonia", "Norway", "Oman", "Pakistan", "Palau",
    "Palestine", "Panama", "Papua New Guinea", "Paraguay", "Peru",
    "Philippines", "Poland", "Portugal", "Qatar", "Romania", "Russia",
    "Rwanda", "Saint Lucia", "Samoa", "Saudi Arabia", "Senegal", "Serbia",
    "Seychelles", "Sierra Leone", "Singapore", "Slovakia", "Slovenia",
    "Solomon Islands", "Somalia", "South Africa", "South Korea",
    "South Sudan", "Spain", "Sri Lanka", "Sudan", "Suriname", "Sweden",
    "Switzerland", "Syria", "Taiwan", "Tajikistan", "Tanzania", "Thailand",
    "Timor-Leste", "Togo", "Tonga", "Trinidad and Tobago", "Tunisia",
    "Turkey", "Turkmenistan", "Tuvalu", "Uganda", "Ukraine",
    "United Arab Emirates", "United Kingdom", "United States", "Uruguay",
    "Uzbekistan", "Vanuatu", "Venezuela", "Vietnam", "Yemen", "Zambia",
    "Zimbabwe", "South Georgia and the South Sandwich Islands",
}

# Regions that are not countries but are useful for regional analysis.
REGION_HINTS = {
    "kermadec islands region": "New Zealand",
    "south of the kermadec islands": "New Zealand",
    "kuril islands": "Russia",
    "south sandwich islands region": "South Georgia and the South Sandwich Islands",
    "mariana islands region": "United States",
    "northern mariana islands": "United States",
    "south georgia and the south sandwich islands": "South Georgia and the South Sandwich Islands",
    "molucca sea": "Indonesia",
    "banda sea": "Indonesia",
    "flores sea": "Indonesia",
    "bali sea": "Indonesia",
    "sunda strait": "Indonesia",
    "loyalty islands": "New Caledonia",
    "new caledonia": "New Caledonia",
    "santa cruz islands": "Solomon Islands",
    "vanuatu": "Vanuatu",
    "fiji region": "Fiji",
    "south of the fiji islands": "Fiji",
    "tonga region": "Tonga",
    "samoa islands region": "Samoa",
    "tuvalu region": "Tuvalu",
    "wallis and futuna": "Wallis and Futuna",
    "french polynesia": "French Polynesia",
    "cook islands": "Cook Islands",
    "pitcairn islands": "Pitcairn Islands",
    "easter island": "Chile",
    "southeast of easter island": "Chile",
    "galapagos islands": "Ecuador",
    "revillagigedo islands": "Mexico",
    "south of the mariana islands": "United States",
    "west of the mariana islands": "United States",
    "bonin islands": "Japan",
    "izu islands": "Japan",
    "ryukyu islands": "Japan",
    "volcano islands": "Japan",
    "japan region": "Japan",
    "off the east coast of honshu": "Japan",
    "near the east coast of honshu": "Japan",
    "hokkaido": "Japan",
    "kyushu": "Japan",
    "shikoku": "Japan",
    "off the coast of oregon": "United States",
    "off the coast of washington": "United States",
    "off the coast of northern california": "United States",
    "off the coast of central california": "United States",
    "off the coast of southern california": "United States",
    "gulf of alaska": "United States",
    "aleutian islands": "United States",
    "alaska peninsula": "United States",
    "andaman islands": "India",
    "nicobar islands": "India",
    "off the coast of sumatra": "Indonesia",
    "off the west coast of northern sumatra": "Indonesia",
    "southwest of sumatra": "Indonesia",
    "java": "Indonesia",
    "sumatra": "Indonesia",
    "sulawesi": "Indonesia",
    "halmahera": "Indonesia",
    "molucca": "Indonesia",
    "timor region": "Timor-Leste",
    "south of timor": "Timor-Leste",
    "lesser sunda islands": "Indonesia",
    "new britain": "Papua New Guinea",
    "new ireland": "Papua New Guinea",
    "bougainville": "Papua New Guinea",
    "south of the solomon islands": "Solomon Islands",
    "solomon islands": "Solomon Islands",
    "vanuatu islands": "Vanuatu",
    "loyalty islands region": "New Caledonia",
    "southeast of the loyalty islands": "New Caledonia",
    "north of new zealand": "New Zealand",
    "off the east coast of the north island of new zealand": "New Zealand",
    "kermadec": "New Zealand",
    "hindu kush": "Afghanistan",
    "pakistan": "Pakistan",
    "tajikistan": "Tajikistan",
    "kyrgyzstan": "Kyrgyzstan",
    "xizang": "China",
    "tibet": "China",
    "sichuan": "China",
    "yunnan": "China",
    "xinjiang": "China",
    "qinghai": "China",
    "gansu": "China",
    "taiwan region": "Taiwan",
    "philippine islands region": "Philippines",
    "mindanao": "Philippines",
    "luzon": "Philippines",
    "visayas": "Philippines",
    "negros": "Philippines",
    "celebes sea": "Indonesia",
    "sulu sea": "Philippines",
    "south china sea": "Philippines",
    "myanmar-china border region": "Myanmar",
    "myanmar": "Myanmar",
    "thailand": "Thailand",
    "laos": "Laos",
    "vietnam": "Vietnam",
    "cambodia": "Cambodia",
    "sumatra region": "Indonesia",
    "nicobar islands region": "India",
    "svalbard and jan mayen": "Norway",
    "north of svalbard": "Norway",
    "svalbard": "Norway",
    "anguilla": "United Kingdom",
    "guadeloupe": "France",
    "saint helena": "United Kingdom",
    "chagos archipelago region": "United Kingdom",
    "macquarie island region": "Australia",
    "west of macquarie island": "Australia",
    "reykjanes ridge": "Iceland",
    "kahramanmaras": "Turkey",
    "pazarcik": "Turkey",
    "tewksbury": "United States",
}

_PATTERNS = []
for name in sorted(COUNTRIES, key=len, reverse=True):
    _PATTERNS.append((re.compile(r"\b" + re.escape(name) + r"\b", re.IGNORECASE), name))
for alias, name in sorted(ALIASES.items(), key=lambda kv: len(kv[0]), reverse=True):
    _PATTERNS.append((re.compile(r"\b" + re.escape(alias) + r"\b", re.IGNORECASE), name))
for hint, name in sorted(REGION_HINTS.items(), key=lambda kv: len(kv[0]), reverse=True):
    _PATTERNS.append((re.compile(r"\b" + re.escape(hint) + r"\b", re.IGNORECASE), name))
for state in sorted(US_STATES, key=len, reverse=True):
    if state != "georgia":
        _PATTERNS.append((re.compile(r"\b" + re.escape(state) + r"\b", re.IGNORECASE), "United States"))


def normalize_country(label):
    """Return a country name, or None for oceanic/unknown features."""
    if not isinstance(label, str) or not label.strip():
        return None
    text = label.strip().lower()

    def lookup(value):
        if value in US_STATES or value in US_ABBREVIATIONS:
            return "United States"
        if "new mexico" in value:  # avoid matching the country "Mexico"
            return "United States"
        if value in COUNTRY_ABBREVIATIONS:
            return COUNTRY_ABBREVIATIONS[value]
        if value in REGION_HINTS:
            return REGION_HINTS[value]
        for pattern, name in _PATTERNS:
            if pattern.search(value):
                return name
        return None

    result = lookup(text)
    if result:
        return result

    # Try again without a leading direction, e.g. "western Texas".
    stripped = _DIRECTION.sub("", text)
    if stripped != text:
        return lookup(stripped)

    return None
