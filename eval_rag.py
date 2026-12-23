import sys

sys.stdout.reconfigure(encoding="utf-8")

from app.rag import search_rules, THRESHOLD

TESTS = [
    ("PF में कर्मचारी का कितना प्रतिशत कटता है?", "PF (Provident"),
    ("PF की वेतन सीमा कितनी है?", "PF (Provident"),
    ("क्या 20 से कम कर्मचारियों पर PF लागू होता है?", "PF coverage"),
    ("ESI में कितना पैसा कटता है?", "ESI (Employees"),
    ("ESI किस सैलरी तक लागू है?", "ESI (Employees"),
    ("ओवरटाइम का रेट क्या है?", "Overtime"),
    ("दिन में कितने घंटे काम के बाद ओवरटाइम मिलता है?", "Overtime"),
    ("5 साल बाद ग्रेच्युटी कैसे निकलती है?", "Gratuity"),
    ("बेसिक और DA में कौन सा वेतन गिना जाता है?", "Definition of wages"),
    ("उत्तर प्रदेश में न्यूनतम मजदूरी कितनी है?", "Minimum wages"),
    ("आज मौसम कैसा है?", None),
    ("बिरयानी की रेसिपी बताओ", None),
]

passed = 0
for q, expect in TESTS:
    hits = search_rules(q, k=3, max_distance=2); hit = hits[0]
    if expect is None:
        ok = hit["distance"] > THRESHOLD
    else:
        ok = any(h["topic"].startswith(expect) and h["distance"] <= THRESHOLD for h in hits)
    passed += ok
    print("PASS" if ok else "FAIL", hit["distance"], "|", q, "->", " / ".join(h["topic"][:25] for h in hits))

print(f"\n{passed}/{len(TESTS)} passed (threshold {THRESHOLD})")