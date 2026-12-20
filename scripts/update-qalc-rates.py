#!/usr/bin/env python3
import os
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date

url = "".join(["https://", "www.cbr.ru", "/scripts/", "XML_daily.asp"])
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
xml_bytes = urllib.request.urlopen(req, timeout=10).read()
root = ET.fromstring(xml_bytes)

rates_rub = {}
for valute in root.findall("Valute"):
    code = valute.find("CharCode").text
    nominal = float(valute.find("Nominal").text.replace(",", "."))
    value = float(valute.find("Value").text.replace(",", "."))
    rates_rub[code] = value / nominal

eur_rub = rates_rub["EUR"]
today = date.today().isoformat()

cubes = [f'      <Cube currency="RUB" rate="{eur_rub:.6f}"/>']
for code, rate_in_rub in rates_rub.items():
    if code == "EUR":
        continue
    rate_in_eur = eur_rub / rate_in_rub
    cubes.append(f'      <Cube currency="{code}" rate="{rate_in_eur:.6f}"/>')

xml_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<gesmes:Envelope xmlns:gesmes="http://gesmes.org" xmlns="http://ecb.int">
  <Cube>
    <Cube time="{today}">
{chr(10).join(cubes)}
    </Cube>
  </Cube>
</gesmes:Envelope>
"""

out_dir = os.path.expanduser("~/.local/share/qalculate")
os.makedirs(out_dir, exist_ok=True)
with open(os.path.join(out_dir, "eurofxref-daily.xml"), "w", encoding="utf-8") as f:
    f.write(xml_content)

print(f"OK: загружено валют: {len(cubes)}, 1 USD = {rates_rub['USD']:.2f} RUB")
