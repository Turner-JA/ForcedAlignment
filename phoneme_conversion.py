import sys
from pathlib import Path
from praatio import textgrid

# ==========================================
# 1. INPUT FILES
# ==========================================

original_file = sys.argv[1]
aligned_file = sys.argv[2]
output_filename = sys.argv[3]

original_grid = textgrid.openTextgrid(
    original_file,
    includeEmptyIntervals=True
)

aligned_grid = textgrid.openTextgrid(
    aligned_file,
    includeEmptyIntervals=True
)

# ==========================================
# 2. PHONE-TO-PHONEME CONVERSIONS
# ==========================================

PHONE_MAP = {
    'cʰ': 'k',
    'm̩': 'm',
    'n̩': 'n',
    'ɟ': 'g',
    'ɡ': 'g',
    'ɫ̩': 'l',
    'ɫ': 'l',
    'c': 'k',
    'cʷ': 'kʷ',
    'kʰ': 'k',
    'pʰ': 'p',
    'tʰ': 't',
    'ɲ' : 'n',
    'd̪': 'ð',
    't̪': 'θ',
    'ç': 'h',
    'ɛː': 'ɛ',
    'ɜː': 'ɜ',
    'ɟʷ': 'gʷ',
    'ʉː': 'ʉ',
    'iː': 'i',
    'ʎ': 'l',
    'ɒː': 'ɔ',
    'ɑː': 'ɑ',
    'ʔ': 't'
}

# ==========================================
# 3. IDENTIFY MFA PHONE TIER
# ==========================================

phone_names = [
    name for name in aligned_grid.tierNames
    if name.lower().strip() in ("phone", "phones")
    or name.lower().strip().endswith(
        (" - phones", " - phone")
    )
]

if len(phone_names) != 1:
    raise ValueError(
        f"Expected one phone tier. "
        f"Available tiers: {aligned_grid.tierNames}"
    )

phone_tier = aligned_grid.getTier(phone_names[0])

# ==========================================
# 4. ADD MFA TIERS EXCEPT PHONE TIER
# ==========================================

for tier_name in aligned_grid.tierNames:

    if tier_name in phone_names:
        continue

    tier = aligned_grid.getTier(tier_name)

    new_name = tier_name

    while new_name in original_grid.tierNames:
        new_name = "MFA_" + new_name

    new_tier = textgrid.IntervalTier(
        new_name,
        tier.entries,
        minT=original_grid.minTimestamp,
        maxT=original_grid.maxTimestamp
    )

    original_grid.addTier(new_tier)

# ==========================================
# 5. GENERATE PHONEME ENTRIES
# ==========================================

phoneme_entries = []

for start, end, label in phone_tier.entries:

    # Apply phone-to-phoneme mapping

    label = PHONE_MAP.get(label, label)

    # Split palatalised and labialised segments

    if len(label) > 1 and label.endswith(("ʲ", "ʷ")):

        midpoint = start + (end - start) / 2

        base = label[:-1]

        glide = "j" if label.endswith("ʲ") else "w"

        phoneme_entries.append(
            (start, midpoint, base)
        )

        phoneme_entries.append(
            (midpoint, end, glide)
        )

    else:

        phoneme_entries.append(
            (start, end, label)
        )

# ==========================================
# 6. ADD PHONEME TIER
# ==========================================

phoneme_name = "phonemes"

if phoneme_name in original_grid.tierNames:
    raise ValueError("The original TextGrid already contains a phonemes tier.")

original_grid.addTier(
    textgrid.IntervalTier(
        phoneme_name,
        phoneme_entries,
        minT=original_grid.minTimestamp,
        maxT=original_grid.maxTimestamp
    )
)

# ==========================================
# 7. SAVE COMPLETE TEXTGRID
# ==========================================

original_grid.save(
    output_filename,
    format="long_textgrid",
    includeBlankSpaces=True
)

print("\nPhoneme conversion complete.")

print("\nFinal TextGrid tiers:")

for name in original_grid.tierNames:
    print(" -", name)

print(f"\nSaved: {output_filename}")
