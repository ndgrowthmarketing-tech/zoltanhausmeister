#!/usr/bin/env python3
"""
Elérhetőségek frissítése az egész weboldalon EGY helyről.

Használat:
  1. Írd át a telefonszámot / e-mailt a kontakt.json fájlban.
  2. Futtasd ebben a mappában:   python3 kontakt-aktualisieren.py
  3. Töltsd fel (commit + push) a módosult fájlokat.

A script minden .html fájlban lecseréli:
  - a tel:-linkeket (pl. href="tel:+4915209079453")
  - a látható telefonszámot (bármilyen tagolással írták)
  - a mailto:-linkeket és a látható e-mail-címet
  - a strukturált adatokat (JSON-LD "telephone" / "email")
A régi értékeket magától felismeri, így nem kell tudnod, mi volt előtte.
Az oldal statikus HTML marad, ezért SEO szempontból nem változik semmi.
"""
import glob
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)

with open("kontakt.json", encoding="utf-8") as f:
    cfg = json.load(f)

new_tel_display = cfg["telefon"].strip()
new_tel_digits = "+" + re.sub(r"\D", "", new_tel_display)
new_email = cfg["email"].strip()

files = sorted(glob.glob("*.html"))
texts = {f: open(f, encoding="utf-8").read() for f in files}
everything = "\n".join(texts.values())

# Régi értékek felismerése a linkekből
old_tels = set(re.findall(r'tel:(\+?\d+)', everything))
old_tels |= set("+" + re.sub(r"\D", "", t) for t in re.findall(r'"telephone"\s*:\s*"([^"]+)"', everything))
old_emails = set(re.findall(r'mailto:([^"?\s<>]+)', everything))
old_emails |= set(re.findall(r'"email"\s*:\s*"([^"]+)"', everything))

old_digits = {re.sub(r"\D", "", t) for t in old_tels}

# Látható telefonszám: +49 vagy 0 kezdetű, szóközzel / - / / tagolt
phone_text = re.compile(r'\+?\d[\d \-/()]{6,}\d')


def fix_phone_text(m):
    d = re.sub(r"\D", "", m.group(0))
    return new_tel_display if d in old_digits else m.group(0)


changed = 0
for f, s in texts.items():
    o = s
    for t in old_tels:
        s = s.replace("tel:" + t, "tel:" + new_tel_digits)
    s = re.sub(r'("telephone"\s*:\s*")[^"]*(")', lambda m: m.group(1) + new_tel_display + m.group(2), s)
    # Csak a tagokon kívüli szövegben és a JSON-LD-n kívül cseréljük a látható számot
    s = re.sub(r'>([^<]*)<', lambda m: ">" + phone_text.sub(fix_phone_text, m.group(1)) + "<", s)
    for e in old_emails:
        if e != new_email:
            s = s.replace(e, new_email)
    if s != o:
        with open(f, "w", encoding="utf-8") as fh:
            fh.write(s)
        changed += 1
        print("frissítve:", f)

print(f"\nKész: {changed} fájl módosult.  Telefon: {new_tel_display}  |  E-mail: {new_email}")
