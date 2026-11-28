# Gujarat data brief for the Cropwise dashboard

Last updated: 28 Nov 2026. Everything below comes from sources I read during research. Items marked **UNVERIFIED** are from general knowledge and must be checked before use. Do not add a number to the dashboard without a source, a date and an evidence grade.

---

## 1. Headline numbers

| Figure | Value | Source | Notes |
|---|---|---|---|
| Salt-affected land in India | 6.73 Mha (3.77 Mha sodic, 2.96 Mha saline) | ICAR-CSSRI (Sharma, 2019) and CSSRI manual, Table 1 | Totals 6,727,468 ha |
| Salt-affected land in Gujarat | 2,222,000 ha (1,680,570 saline, 541,430 sodic) | ICAR-CSSRI RRS Bharuch Technical Manual 2017/07, Table 2 | Sums match the district table. Gujarat is about 33% of India's total (my arithmetic) |
| Alternative Gujarat estimate | 21.05 lakh ha (4.62 lakh coastal saline, 10.98 lakh inland saline, 5.45 lakh inland alkali) | Chinchmalatpure, J. Indian Soc. Coastal Agric. Res. 36(2) | Different classification. Show both as a range |
| Another estimate | 22.2 lakh ha, 76% saline and 24% sodic | Agropedology paper (AAZ) on a GIS database for western and central India | Spread: coastal 18%, arid 24%, alluvial 22%, other 36% |
| Another estimate | 2.23 Mha | Sharma et al. (Frontiers), quoted by IndiaSpend | |
| Gujarat's coastline | 1,600 km, the longest in India | Multiple sources (ICAR, Business Standard) | Kachchh has about 350 km of it (PMC10541406) |
| Gujarat's share of coastal salt-affected soils | About 50% of the coastal region total | CSSRI coastal database record (KRISHI) | Seven states and one union territory, 46 districts |
| Salt-affected black soils (Vertisols) | About 0.12 Mha | CSSRI RRS Bharuch | Bara tract (Amod, Vagra, Jambusar talukas of Bharuch), Bhal area, parts of Vadodara, Surat and Ahmedabad |
| Coastal land affected by salinity ingress in Saurashtra | About 700,000 ha, with yield drops of up to 90% in some places | Tata Trusts Horizons (2023) | Groundwater salinity has crept up to 15 km inland. Journalistic source, grade C |
| Share of national monetary loss | Gujarat and Uttar Pradesh together about 79% | IndiaSpend, citing a Sharma et al. paper | Quote with care. Check the original paper first |

**Wording trap:** CSSRI's pages say 2.22 Mha in Gujarat "has gone out of cultivation due to waterlogging and salinity". The manual's table says 2.22 Mha is "salt affected". These are not the same claim. Use "salt-affected" in the dashboard.

---

## 2. District data (file: `data/gujarat_salt_affected_by_district.csv`)

Top five districts by total area (ha): Kachchh 620,766 (27.9%), Banaskantha 294,962 (13.3%), Ahmadabad 277,907 (12.5%), Mehsana 243,761 (11.0%), Surendranagar 233,429 (10.5%). The file has all 15 districts, and its totals match the state totals.

**Boundary problem:** this table uses the old 15-district structure. Gujarat now has more districts (for example Morbi, Botad, Gir Somnath and Devbhumi Dwarka were created from older ones). To map it:
- either draw the map with old-district boundaries (best for matching the data), or
- dissolve current district boundaries back into the old ones.
Do not split an old district's number across new ones without a stated rule.

The `coastal_assumed` column in the CSV is my own classification. Verify it.

---

## 3. Regions to feature

| Region | What the sources say | Source |
|---|---|---|
| **Kachchh** | Largest salt-affected area (607,336 ha saline). Sandy to sandy-loam saline soils in the Kutch agro-climatic region. Halophytes found include Suaeda nudiflora, Aeluropus lagopoides, Sporobolus marginatus and Cressa cretica | CSSRI manual; Indian Farming (ICAR) |
| **Saurashtra coast** (Bhavnagar, Amreli, Junagadh, Jamnagar) | Seawater ingress into groundwater; farmers report lost sorghum, millet and groundnut yields | Tata Trusts; IndiaSpend; CGWB (Rajya Sabha answer) |
| **Bhal and Bara tracts** (Ahmedabad, Bharuch, Vadodara) | Saline black soils (Vertisols). Desi cotton trials | CSSRI RRS Bharuch |
| **South Gujarat coast** (Surat, Navsari, Valsad) | Smaller areas. Government plan in 2003 named Hansot (Bharuch), Olpad and Choryasi (Surat), Jalalpore (Navsari) and Dhandhuka-Dhrol (Ahmedabad) as hotspots | Business Standard (2003, old but shows hotspots) |
| **North Gujarat** (Banaskantha, Mehsana, Surendranagar) | Inland saline and sodic land | CSSRI manual table |

Rainfall figures found: Bharuch averaged 753 mm (1975 to 2011) against 895 mm for the earlier comparison period, and South Gujarat about 1,207 mm (Chinchmalatpure). Get climate for the dashboard from NASA POWER, not from this paper.

---

## 4. Crops and plants evidenced for Gujarat

Evidence grade is my proposal: A = multi-year trial in the same zone, B = trial or official record from a similar zone, C = secondary or review, D = no direct data.

| Crop or plant | Gujarat-specific numbers found | Source | Grade |
|---|---|---|---|
| **Desi cotton G Cot 23** (Gossypium herbaceum) | Seed cotton 1.7 to 1.8 t/ha at 9.4 to 10.2 dS/m in Dhandhuka (Ahmedabad). Yielded well up to 11.2 dS/m in trials. On-farm 1.8 to 1.9 t/ha in Bhal and Bara tracts. Spread to Bharuch, Anand, Ahmedabad and Junagadh | ICAR news; CSSRI manual | A or B |
| **Desi cotton CSC-057** | Salt tolerant to ECe 9.0 dS/m. 14.6 q/ha seed cotton, 8.1% above the check variety | PSA livelihood portal listing | B (portal listing, TRL 6) |
| **Desi cotton CSC-025** | Listed as salt-tolerant, high-yield Asiatic cotton for Gujarat | PSA livelihood portal listing | C (no numbers seen) |
| **Dill** (Anethum graveolens) | 2.6 q/ha seed on residual moisture. About Rs 16,500/ha net return, benefit-cost ratio 2.75 under saline irrigation | CSSRI manual | B |
| **Forage grasses** (Dichanthium annulatum, Leptochloa fusca) | Suit soils up to 8 to 10 dS/m. 1.9 t/ha and 3.2 t/ha on moderately saline soils | CSSRI manual | B |
| **Papaya, banana, ajwain, coriander, bottle gourd, tomato, brinjal** | Described as having favourable benefit-cost ratios in an integrated farming model. No figures seen | CSSRI manual | C |
| **Wheat, cumin, castor, pearl millet (bajra)** | Listed for Gujarat's salt-affected zones (Bhal, Middle Gujarat). No yields or salinity limits given | CSSRI manual, zone table | D until data found |
| **Salvadora persica** (tree) | Grows on saline black soil up to 55 dS/m. Salinity falls by the fourth year, allowing intercropping. About Rs 7,000/ha reported return | CSSRI manual | C |
| **Other trees** (Eucalyptus, Pongamia, jamun, aonla) | Recommended in the integrated model. No figures | CSSRI manual | D |
| **Salicornia brachiata** | Occurs naturally along the Gujarat coast. A CSMCRI scientist warned it needs lots of water and should be grown near the coast so high tides flush salt, and that plant-salt extraction costs more than ordinary salt | Down To Earth; Stanley (coastal development journal) | D for economics |
| **Other halophytes** (Suaeda fruticosa, S. nudiflora, S. maritima, Aeluropus lagopoides, Urochondra setulosa, Cressa cretica, mangrove Avicennia marina) | Found on Gujarat's saline land. Some are palatable fodder. No yield or income data seen | PMC10541406; Indian Farming; FAO talk (Arora) | D |
| **Generic salt-tolerant cultivars** (not Gujarat-specific) | Rice CSR series, wheat KRL series, chickpea Karnal Chana-1, mustard CS 52 to 58, dhaincha CSD-123 and CSD-137 | CSSRI manual, Table 7 | Not proven for Gujarat. Treat as candidates |

**What is missing:** I found no Gujarat yield, price or income data for wheat, cumin, castor or bajra under salinity, and none for halophyte cash crops. The dashboard should show these as "insufficient data" rather than estimates.

**Sensitive crops widely grown in Gujarat** (from the FAO salt-tolerance table): groundnut is moderately sensitive (threshold 3.2 dS/m, slope 29), and mango, banana and lemon are rated sensitive. A Gujarat demo should show the engine warning about these.

---

## 5. Mapping plan

**Layers for a first version**
1. District choropleth: saline, sodic and total hectares (from the CSV). Add a toggle for saline vs sodic.
2. Coastal flag or highlight for coastal districts.
3. Salinity raster overlay: the ISRIC / Wageningen global soil salinity map (layers for 1986, 1992, 2000, 2002, 2005, 2009, 2016; 1 km; validation accuracy 67 to 70%, CC BY 4.0). Coarse. Use it for context, not for field decisions.
4. Optional: Hassani et al. (2020) global ECe and ESP dataset (Mendeley Data, 1980 to 2018, surface 0 to 30 cm). Check the README and licence.
5. Points: ICAR-CSSRI Regional Research Station, Maktampur, Bharuch (a seed and expertise source), plus Krishi Vigyan Kendras (to be listed and verified), and mandis from Agmarknet.

**Boundaries (open sources)**
- Data{Meet} maps (GeoJSON, ODbL licence): check district coverage.
- GADM (district and taluka boundaries): check the licence terms before reuse.
- OpenStreetMap Gujarat administrative boundaries.
Check each for current district names and licence before you ship.

**Libraries:** Plotly or Folium for the choropleth, pydeck for rasters. Pre-render any raster to tiles or a simplified GeoJSON so the free-tier app stays fast.

**Optional advanced:** Sentinel-2 salinity indices via Google Earth Engine. A CRAN package `SoilSaltIndex` computes 24 salinity indices. Published studies (Gujarat coastal and Karnataka) used this approach. It needs an Earth Engine account and time, so treat it as future work.

---

## 6. Data sources and APIs

| Data | Source | Access | Status |
|---|---|---|---|
| Climate (rain, temperature, solar) | NASA POWER | REST, JSON or CSV | Endpoint pattern **verified** from NASA docs |
| Market prices | Agmarknet via data.gov.in | REST, needs a free API key | Dataset exists. Endpoint and resource ID **UNVERIFIED** |
| Historical prices | Ashoka CEDA Agmarknet portal | Download | Verified exists: daily prices and arrivals for 344 commodities in 650+ districts, from 2000. Check terms |
| Soil properties | ISRIC SoilGrids | REST or WCS | Resolution 250 m, six depths. REST URL and property list **UNVERIFIED**. Salinity not documented |
| Soil salinity | ISRIC salinity map; Hassani et al. dataset | Download | Verified exists |
| Crop tolerance | FAO Irrigation and Drainage Paper 29, Table A1.1 | Web page | Verified. Copy values into the crop table with the page URL |
| Variety data | ICAR-CSSRI, PSA livelihood portal, NIAP policy briefs | Web, manual | Manual entry |

### NASA POWER (verified pattern)
Daily point data, AG community, up to 20 parameters per request:

```python
import requests

BASE = "https://power.larc.nasa.gov/api/temporal/daily/point"

params = {
    "parameters": "T2M,T2M_MAX,T2M_MIN,PRECTOTCORR,ALLSKY_SFC_SW_DWN",
    "community": "AG",
    "longitude": 72.8,   # example: near Bharuch (check coordinates)
    "latitude": 21.7,
    "start": "20240101",
    "end": "20241231",
    "format": "JSON",
}

response = requests.get(BASE, params=params, timeout=30)
response.raise_for_status()
data = response.json()
```

A climatology endpoint also exists: `/api/temporal/climatology/point?parameters=T2M&community=AG&longitude=..&latitude=..&format=JSON`. The docs I read did not state whether an API key is required, so check the API page at https://power.larc.nasa.gov/api/pages/ (OpenAPI specs are linked from https://power.larc.nasa.gov/llms.txt). Confirm the parameter names there before use.

### Agmarknet through data.gov.in (UNVERIFIED template)
The pattern below is from general knowledge, not confirmed in my research. Get the real resource ID and key from the dataset page, "Variety-wise Daily Market Prices Data of Commodity", after registering on data.gov.in. One related resource page said no API exists for it, so check which resource has the live web service.

```python
import requests

API_KEY = "YOUR_KEY"          # keep in an environment variable, never commit
RESOURCE_ID = "CHECK_ON_DATA_GOV_IN"
URL = f"https://api.data.gov.in/resource/{RESOURCE_ID}"

params = {
    "api-key": API_KEY,
    "format": "json",
    "limit": 100,
    "filters[state]": "Gujarat",
}

response = requests.get(URL, params=params, timeout=30)
```

If the live API is slow or unavailable, use the CEDA Ashoka historical download and cache it as CSV.

### SoilGrids (UNVERIFIED)
ISRIC's documentation I read confirms 250 m resolution and six standard depths but did not show the REST URL or a list of properties. Check https://docs.isric.org/globaldata/soilgrids/ and use it for texture, pH and organic carbon. It does not document salinity, so take salinity from the salinity map above.

---

## 7. What to show on the dashboard (suggested)

**For researchers and departments**
- KPI tiles: Gujarat salt-affected area 2.22 Mha (range 2.1 to 2.23 Mha across sources), saline 1.68 Mha, sodic 0.54 Mha, about one-third of India's total, 1,600 km coastline.
- Map: district choropleth, saline vs sodic toggle, coastal highlight, salinity raster overlay.
- Bar chart: top districts by area, with saline and sodic stacked.
- Crop table per district: candidate crops, salinity tolerance, evidence grade, source link.
- Cropwise outputs: P10, P50, P90 net return, probability of loss, nutrition per hectare.
- Climate panel from NASA POWER for the selected district.
- Price panel from Agmarknet for the crops in the selected district's mandis.
- A "data quality" panel showing sources, dates and grades. Show where data is missing.

---

## 8. Gaps and cautions

- No field-level salinity data for Gujarat in anything I found. District totals and a 1 km raster are the best available. State this plainly.
- Several total-area estimates disagree (2.105, 2.22, 2.222, 2.23 Mha). Show a range with sources.
- The district table dates from the 2017 manual and uses old boundaries.
- Prices for halophyte products (Salicornia, Suaeda) were not found. Do not invent them.
- Crop yields for wheat, cumin, castor and bajra on salty land in Gujarat were not found.
- Journalistic figures (IndiaSpend, Tata Trusts, Business Standard) should be graded C and labelled as such.

---

## 9. Sources

- ICAR-CSSRI RRS Bharuch, Technical Manual 2017/07 (district table, crops, halophytes): https://krishi.icar.gov.in/jspui/bitstream/123456789/10792/1/Reclamation%20and%20Management.pdf
- Chinchmalatpure, Assessment and Management of Natural Resources of Coastal Gujarat (ISCAR): https://epubs.icar.org.in/index.php/JISCAR/article/view/89000
- ICAR news, Herbaceum cotton for saline soils of Gujarat: https://icar.org.in/node/2251
- CSSRI RRS Bharuch pages: https://cssri.res.in/rrs-bharuch and https://cssri.res.in/bharuch-rrs
- PSA listings CSC-057 and CSC-025: https://www.psa.gov.in/livelihood/10130 and https://psa.gov.in/livelihood/10129
- CSSRI coastal database record (KRISHI): https://krishi.icar.gov.in/ohs-2.3.1/index.php/record/view/735515
- Agropedology paper on salt-affected soils of western and central India: https://epubs.icar.org.in/index.php/AAZ/article/view/63743/26256
- IndiaSpend, Gujarat saltwater ingress: https://www.indiaspend.com/agriculture/in-gujarat-agriculture-in-stress-due-to-saltwater-ingress-882484
- Tata Trusts Horizons, "No longer at sea": https://horizons.tatatrusts.org/2023/april/tata-trusts-horizons-no-longer-at-sea-cspc.html
- Business Standard (2003) salinity ingress plan: https://www.business-standard.com/article/economy-policy/plan-to-contain-salinity-ingress-in-gujarat-103123101080_1.html
- Halophytes of Kachchh (PMC): https://pmc.ncbi.nlm.nih.gov/articles/PMC10541406
- Down To Earth on Salicornia: https://www.downtoearth.org.in/news/taste-of-waste-13119
- ISRIC global soil salinity map: https://data.isric.org/geonetwork/srv/api/records/c59d0162-a258-4210-af80-777d7929c512
- Hassani et al. (2020) dataset: https://data.mendeley.com/datasets/v9mgbmtnf2
- NASA POWER daily API docs: https://power.larc.nasa.gov/docs/services/api/temporal/daily/
- Agmarknet on data.gov.in: https://www.data.gov.in/resource/variety-wise-daily-market-prices-data-commodity
- Ashoka CEDA Agmarknet: https://agmarknet.ceda.ashoka.edu.in/README.html
- FAO crop salt tolerance (Table A1.1): https://www.fao.org/3/Y4263E/y4263e0e.htm
- Data{Meet} village boundaries project: https://projects.datameet.org/indian_village_boundaries
