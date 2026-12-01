# Analytical answers

Snapshot: 136,861 USGS events, 10 September 2021 to 9 September 2026.
The numbers below come from `scripts/analytics.py` and match `sql/queries.sql`.

This file answers 26 of the 30 analyst questions. Questions 4, 12 and 17 need a
continent field, which the USGS feed does not have. Question 29 needs a time- and
distance-based self-join and is left out.

## Data notes

- `country` is the suffix parsed from `place`; it can be a state, a ridge or a
  sea. `country_name` is the normalised country and is NULL for oceanic features.
  131,967 events (96.4%) get a country; 4,894 do not.
- Q21, Q22, Q25, Q26 and Q30 use `country_name`. Q24 uses the raw suffix
  because the question asks for regions, not countries.
- USGS has no casualty or economic-loss fields. Q11 uses `felt` (the number of
  "Did You Feel It?" reports) and Q13 uses `sig` (significance, 0-3000) as impact
  proxies.
- `tsunami` is a USGS flag, not proof that a tsunami happened.
- Depth bands follow `clean_data.py`: shallow < 70 km, intermediate 70-300 km,
  deep >= 300 km. Q3 uses the tighter < 50 km from the brief.
- 2021 starts in September and 2026 ends in September, so their yearly counts
  are partial.

## Magnitude and depth

**1. Top 10 strongest earthquakes**

| # | Place | Mag | Depth (km) | Year |
|---|---|---|---|---|
| 1 | 2025 Kamchatka Peninsula, Russia | 8.8 | 35.0 | 2025 |
| 2 | Pazarcik / Kahramanmaras, Turkey | 7.8 | 10.0 | 2023 |
| 3 | 140 km E of Petropavlovsk-Kamchatsky, Russia | 7.8 | 27.0 | 2025 |
| 4 | 25 km SW of Kablalan, Philippines | 7.8 | 57.0 | 2026 |
| 5 | 64 km NNW of Ende, Indonesia | 7.8 | 10.0 | 2026 |
| 6 | Southeast of the Loyalty Islands | 7.7 | 18.1 | 2023 |
| 7 | 2025 Mandalay, Myanmar | 7.7 | 10.0 | 2025 |
| 8 | 70 km E of Kainantu, Papua New Guinea | 7.6 | 116.0 | 2022 |
| 9 | 35 km SSW of Aguililla, Mexico | 7.6 | 26.9 | 2022 |
| 10 | Pulau Pulau Tanimbar, Indonesia | 7.6 | 105.0 | 2023 |

**2. Top 10 deepest earthquakes**

All ten are in the Vanuatu-Fiji subduction zone and fall between 664.7 and
683.6 km. The deepest is 206 km ENE of Sola, Vanuatu, at 683.6 km (M4.0, 2026).
The shallowest of the ten is 279 km ESE of Labasa, Fiji, at 664.7 km.

**3. Shallow earthquakes under 50 km with magnitude above 7.5**

Eleven events qualify. The strongest is the M8.8 Kamchatka event at 35 km. The
others are the two M7.8 events in 2023 and 2026, the M7.7 Loyalty Islands and
Mandalay events, and six M7.6 events (Aguililla, Gamut, George Town, Drake
Passage, Aomori and Ende). Full list in the SQL file and dashboard.

**5. Average magnitude per magnitude type**

| magType | Events | Avg mag |
|---|---:|---:|
| mwb | 27 | 5.763 |
| mww | 6,439 | 5.355 |
| mb | 73,083 | 4.417 |
| mwr | 2,524 | 4.317 |
| mw | 559 | 3.915 |
| md | 11,733 | 3.052 |
| ml | 41,879 | 2.896 |
| ml(texnet) | 145 | 2.884 |
| mb_lg | 431 | 2.774 |

`mwb` and `mww` are moment magnitudes used for larger events, so their averages
are not comparable with the local magnitudes (`ml`, `md`) used for small ones.

## Time analysis

**6. Year with the most earthquakes.** 2025, with 29,202 events. Next are 2023
(27,301) and 2022 (26,911). 2021 has 8,145 because it starts in September, and
2026 has 20,149 because it stops in September.

**7. Month with the most earthquakes.** July, with 13,286 events, just ahead of
December (13,139) and August (12,052). The spread across months is small.

**8. Day of week with the most earthquakes.** Tuesday, with 19,842 events.
Thursday is lowest with 19,198. The range is about 3%, so there is no meaningful
weekday pattern.

**9. Earthquakes per hour of day.** Counts are flat: 5,408 at 12:00 UTC to 6,050
at 04:00 UTC. No time-of-day cycle.

**10. Most active reporting network.**

| Network | Events |
|---|---:|
| us | 103,940 |
| ak | 10,072 |
| pr | 8,909 |
| nc | 3,311 |
| tx | 3,215 |

The USGS national network reports about 76% of the catalogue.

## Impact, alerts and quality

**11. Top 5 places by casualties.** There is no casualty field. Ranked by felt
reports:

| Place | Felt reports | Events | Max mag |
|---|---:|---:|---:|
| 2024 Tewksbury, New Jersey | 184,673 | 1 | 4.8 |
| 21 km SE of Greenback, Tennessee | 45,935 | 1 | 4.1 |
| 5 km S of Julian, CA | 43,227 | 3 | 5.2 |
| 9 km SE of York Harbor, Maine | 42,440 | 1 | 3.8 |
| 1 km SE of Boulder Creek, CA | 33,078 | 1 | 4.6 |

These are populated areas where many people felt small events, not places with
the most deaths.

**13. Average economic loss by alert level.** There is no loss field. Average
significance by alert level:

| Alert | Events | Avg significance | Avg mag |
|---|---:|---:|---:|
| red | 24 | 2,280.88 | 6.81 |
| orange | 22 | 1,192.14 | 6.25 |
| yellow | 125 | 805.50 | 6.00 |
| green | 3,931 | 482.51 | 5.39 |

**14. Reviewed vs automatic.** Reviewed 136,094 (99.44%); automatic 767 (0.56%).

**15. Count by earthquake type.** Earthquake 135,723; mining explosion 1,001;
ice quake 81; explosion 16; volcanic eruption 12; other event 9; quarry blast 8;
landslide 7; experimental explosion 2; mine collapse 1; accidental explosion 1.

**16. Earthquakes by data type.** An event can have several types, so the counts
overlap. The main ones: origin 136,861; phase-data 136,854; dyfi 21,310;
shakemap 9,482; moment-tensor 8,029; nearby-cities 5,674; scitech-link 5,459;
losspager 4,102; focal-mechanism 3,637.

**18. Events with high station coverage.** With the threshold at `nst > 100`,
8,614 events qualify. The best covered is 11 km W of Anamizu, Japan (619
stations, M5.4, 2024), followed by 120 km ENE of Ozernovskiy, Russia (566) and
111 km N of Yakutat, Alaska (516).

**19. Tsunami-flagged events per year.**

| Year | Flagged |
|---|---:|
| 2021 | 36 |
| 2022 | 136 |
| 2023 | 119 |
| 2024 | 114 |
| 2025 | 142 |
| 2026 | 40 |

**20. Count by alert level.** None 132,759; green 3,931; yellow 125; red 24;
orange 22.

## Seismic patterns and trends

**21. Top 5 countries by average magnitude** (minimum 50 events):

| Country | Events | Avg mag |
|---|---:|---:|
| South Georgia and the South Sandwich Islands | 2,070 | 4.677 |
| Micronesia | 164 | 4.675 |
| New Caledonia | 910 | 4.643 |
| Panama | 245 | 4.622 |
| Australia | 386 | 4.613 |

Remote and oceanic countries only record events above the local detection
threshold, so their averages are higher. This is a detection bias, not proof
that their earthquakes are stronger.

**22. Countries with shallow and deep events in the same month.** Nineteen
countries qualify. The leaders:

| Country | Months with both | Shallow | Deep | Total |
|---|---:|---:|---:|---:|
| Tonga | 61 | 1,716 | 553 | 3,116 |
| Japan | 60 | 5,169 | 352 | 6,467 |
| Indonesia | 59 | 6,010 | 277 | 8,799 |
| New Zealand | 58 | 2,365 | 174 | 2,993 |
| Fiji | 57 | 290 | 3,551 | 3,995 |
| Russia | 55 | 5,415 | 121 | 6,402 |
| United States | 53 | 45,301 | 158 | 51,632 |
| Timor-Leste | 50 | 164 | 166 | 828 |

The other eleven are the Philippines, Papua New Guinea, Vanuatu, Wallis and
Futuna, Argentina, Solomon Islands, Italy, Bolivia, Peru, China and Afghanistan.

**23. Year-over-year growth in global earthquakes.**

| Year | Total | Previous | Growth |
|---|---:|---:|---:|
| 2021 | 8,145 | - | - |
| 2022 | 26,911 | 8,145 | +230.40% |
| 2023 | 27,301 | 26,911 | +1.45% |
| 2024 | 25,153 | 27,301 | -7.87% |
| 2025 | 29,202 | 25,153 | +16.10% |
| 2026 | 20,149 | 29,202 | -31.00% |

The 2022 jump and the 2026 drop are calendar artefacts: 2021 starts in
September and 2026 ends in September. For a fair trend, compare 2022-2025.

**24. Three most seismically active regions.** Score = 60% normalised event
count + 40% normalised average magnitude:

| Region | Events | Avg mag | Score |
|---|---:|---:|---:|
| Alaska | 30,779 | 3.02 | 0.848 |
| Indonesia | 8,322 | 4.50 | 0.531 |
| Russia | 6,181 | 4.47 | 0.487 |

Alaska wins on volume. Indonesia and Russia are the strongest large regions by
average magnitude. Regions are place suffixes, so Alaska is separate from the
rest of the US.

## Depth, location and reliability

**25. Average depth per country within 5 degrees of the equator**
(minimum 10 events):

| Country | Events | Avg depth (km) |
|---|---:|---:|
| Philippines | 521 | 106.35 |
| Papua New Guinea | 1,076 | 71.73 |
| Peru | 77 | 64.12 |
| Indonesia | 5,348 | 62.50 |
| Ecuador | 373 | 52.70 |
| Colombia | 125 | 47.57 |

The rest of the list averages under 11 km, mostly shallow continental events in
Uganda, Panama, Tanzania and the Congo.

**26. Highest shallow-to-deep ratio** (minimum 20 events and 5 deep events):

| Country | Events | Shallow | Deep | Ratio |
|---|---:|---:|---:|---:|
| United States | 58,618 | 51,324 | 158 | 324.84 |
| Solomon Islands | 1,088 | 747 | 12 | 62.25 |
| Russia | 6,627 | 5,586 | 121 | 46.17 |
| Philippines | 4,821 | 3,542 | 104 | 34.06 |
| Papua New Guinea | 3,382 | 2,149 | 68 | 31.60 |
| Indonesia | 8,909 | 6,090 | 277 | 21.99 |
| Japan | 6,475 | 5,177 | 352 | 14.71 |
| New Zealand | 3,120 | 2,467 | 174 | 14.18 |
| Vanuatu | 1,961 | 1,040 | 79 | 13.16 |
| Italy | 166 | 132 | 11 | 12.00 |

A high ratio means deep events are rare in that country. Read it with the counts;
the US ratio is driven by Alaska's large shallow catalogue.

**27. Magnitude with and without the tsunami flag.**

| Group | Events | Avg mag |
|---|---:|---:|
| Flagged | 587 | 5.385 |
| Not flagged | 136,274 | 3.861 |
| Difference | - | +1.524 |

**28. Events with the weakest data reliability.** The score averages two scaled
error margins: `0.5 * gap / 360 + 0.5 * rms / max(rms)`. Larger is worse.

| Place | Gap | RMS (s) | nst | Mag | Score |
|---|---:|---:|---:|---:|---:|
| 55 km NW of Kodari, Nepal | 119 | 11.91 | 0 | 5.2 | 0.6653 |
| 6 km NNW of Summerville, Oregon | 307 | 3.73 | 3 | 2.7 | 0.5830 |
| Rat Islands, Aleutian Islands, Alaska | 333.4 | 1.83 | 5 | 3.1 | 0.5400 |
| Fox Islands, Aleutian Islands, Alaska | 349 | 1.06 | 29 | 2.8 | 0.5292 |
| 214 km ESE of Attu Station, Alaska | 342 | 1.20 | 9 | 2.6 | 0.5254 |

The Nepal event has the largest RMS in the dataset. The Aleutian events have the
widest azimuthal gaps, meaning the stations surround the epicentre poorly.

**30. Regions with the most deep-focus earthquakes (depth > 300 km).**

| Region | Deep events | Avg depth (km) | Avg mag |
|---|---:|---:|---:|
| Fiji | 3,728 | 545.7 | 4.37 |
| Tonga | 553 | 472.8 | 4.30 |
| Japan | 352 | 418.3 | 4.33 |
| Indonesia | 277 | 459.9 | 4.41 |
| Timor-Leste | 194 | 447.3 | 4.33 |
| New Zealand | 174 | 389.2 | 4.38 |
| United States | 158 | 406.9 | 4.19 |
| Wallis and Futuna | 137 | 403.7 | 4.32 |
| Russia | 121 | 417.7 | 4.35 |
| Philippines | 104 | 530.7 | 4.28 |

Fiji alone accounts for about 62% of all events deeper than 300 km.

## Thresholds used

| Question | Rule |
|---|---|
| 5 | magType with at least 20 events |
| 18 | `nst > 100` |
| 21 | country with at least 50 events |
| 22 | shallow (< 70 km) and deep (>= 300 km) in the same country-month |
| 24 | region with at least 50 events |
| 25 | country with at least 10 events near the equator |
| 26 | at least 20 events and 5 deep events |
| 30 | `depth_km > 300` |

## Run it

```powershell
# SQL answers
mysql -u root -p global_seismic_trends < sql\queries.sql

# Python answers
python scripts\analytics.py

# Dashboard
streamlit run dashboard\app.py
```
