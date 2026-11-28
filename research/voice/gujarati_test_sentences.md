# Gujarati voice test sentences (speech-to-text + slot extraction)

**Status: DRAFT, machine-written, NOT reviewed by a Gujarati speaker.** For testing the voice pipeline only.
Never show these to farmers as advice (AGENTS.md: no machine-translated advice). A Gujarati-reading teammate must
check spelling and naturalness before we record them. Mark each row `reviewed: yes` once checked.

How to use:
1. Read each Gujarati sentence aloud and record it (phone voice memo is fine). Save as `voice_NN.wav` locally (audio files are gitignored).
2. Send it through the pipeline: Sarvam speech-to-text (translate mode) → English text → slot extraction.
3. Compare the extracted slots with the "Expected slots" column. Note misses in the last column.
4. Also try each sentence fast, slow, and with background noise (fan, outdoors), since farmers will speak in the field.

Slots the farmer page needs: `district`, `soil_signs` (→ saline / sodic / not sure), `water` (well / canal / rain),
`water_salty`, `season` (kharif / rabi / zaid), `crop_now`, `land_size`, `ece` (only if they have a soil test), and the `intent`.

| # | English (what we mean) | Gujarati (draft) | Expected slots | Tests | reviewed | result |
|---|---|---|---|---|---|---|
| 1 | My farm is in Bhavnagar district. | મારું ખેતર ભાવનગર જિલ્લામાં છે. | district=Bhavnagar | place name | no | |
| 2 | A white layer of salt forms on my field. | મારા ખેતરમાં મીઠાનું સફેદ પડ જામી જાય છે. | soil_signs=white_crust → saline | soil sign | no | |
| 3 | When the soil dries it turns hard and cracks, and after rain water stands on top. | જમીન સુકાય ત્યારે કઠણ થઈને ફાટી જાય છે, અને વરસાદ પછી પાણી ઉપર ભરાઈ રહે છે. | soil_signs=hard,cracks,waterlogging → sodic | long sentence, two signs | no | |
| 4 | I irrigate from a well, and the well water is salty. | હું કૂવાથી પિયત કરું છું, અને કૂવાનું પાણી ખારું છે. | water=well, water_salty=yes | two slots in one sentence | no | |
| 5 | We depend only on rain. | અમે ફક્ત વરસાદ પર આધાર રાખીએ છીએ. | water=rain | | no | |
| 6 | We get canal water. | અમને નહેરનું પાણી મળે છે. | water=canal | | no | |
| 7 | I want to sow in the rabi season. | મારે રવી સિઝનમાં વાવેતર કરવું છે. | season=rabi | season word | no | |
| 8 | Last year I grew groundnut, but the yield was very low. | ગયા વર્ષે મેં મગફળી વાવી હતી, પણ ઉત્પાદન બહુ ઓછું આવ્યું. | crop_now=groundnut | crop name, past tense | no | |
| 9 | I have ten vigha of land. | મારી પાસે દસ વીઘા જમીન છે. | land_size=10 vigha | number as a word, local unit | no | |
| 10 | Which crop will give me a profit on this salty land? | આ ખારી જમીનમાં કયો પાક મને નફો આપશે? | intent=recommend | question | no | |
| 11 | Will desi cotton grow here? | અહીં દેશી કપાસ થશે? | intent=check_crop, crop=desi cotton | short question | no | |
| 12 | How much will I earn from wheat per vigha? | ઘઉંમાંથી એક વીઘે મને કેટલી કમાણી થશે? | intent=profit, crop=wheat, unit=vigha | money question | no | |
| 13 | My field has a lot of salt, will cotton work? (mixed Gujarati-English) | મારા ખેતરમાં સોલ્ટ વધારે છે, કોટન ચાલશે? | soil_signs=salty → saline, intent=check_crop, crop=cotton | code-mixing | no | |
| 14 | Where can I get seed of this variety? | આ જાતનું બિયારણ ક્યાંથી મળશે? | intent=seed | | no | |
| 15 | The soil test report says EC is eight. | માટી ચકાસણીના રિપોર્ટમાં ઇસી આઠ લખ્યું છે. | ece=8 (assume dS/m, read back to confirm) | number + unit ambiguity | no | |
| 16 | No, the district is Junagadh, not Jamnagar. | ના, જિલ્લો જામનગર નહીં, જૂનાગઢ છે. | district=Junagadh (correction) | correction, similar names | no | |
| 17 | I don't know what kind of soil it is. | મને ખબર નથી કે જમીન કેવા પ્રકારની છે. | soil_signs=unknown → not sure | "don't know" answer | no | |
| 18 | The crop dries up at the edges of the field near the sea. | દરિયા પાસેના ખેતરના કિનારે પાક સુકાઈ જાય છે. | soil_signs=crop_burn, coastal=yes | indirect sign | no | |

Notes:
- **Vigha** differs by region in Gujarat. Any vigha → hectare conversion needs a sourced value per district before we use it (UNVERIFIED).
- Rows 13 and 16 are the hard cases: code-mixing and a correction. If the pipeline handles those, the simple ones usually work too.
- Read-back sentences ("You said: ... Is that right?") and every answer card must come from reviewed Gujarati templates, not from this file.
