import yaml
from pathlib import Path
from slugify import slugify

INPUT_FILE = Path("data/processen.yaml")
OUTPUT_DIR = Path("docs/processen")

def yaml_list(items):
    if not items:
        return "_Niet gespecificeerd._"

    if isinstance(items, str):
        return f"- {items}"

    return "\n".join([f"- {item}" for item in items])

def value_or_default(value, default="_Niet gespecificeerd._"):
    if value is None or value == "":
        return default
    return value

def render_waardering(waardering):
    if not waardering:
        return "_Niet gespecificeerd._"

    if isinstance(waardering, str):
        return waardering

    lines = []

    if waardering.get("type"):
        lines.append(f"- **Type:** {waardering.get('type')}")

    if waardering.get("criterium"):
        lines.append(f"- **Criterium:** {waardering.get('criterium')}")

    if waardering.get("termijn"):
        lines.append(f"- **Termijn:** {waardering.get('termijn')}")

    if waardering.get("startmoment"):
        lines.append(f"- **Startmoment:** {waardering.get('startmoment')}")

    if waardering.get("voorwaarde"):
        lines.append(f"- **Voorwaarde:** {waardering.get('voorwaarde')}")

    return "\n".join(lines) if lines else "_Niet gespecificeerd._"

def render_andere_waardering(andere_waardering):
    if not andere_waardering:
        return "_Geen afwijkende waardering opgenomen._"

    lines = []

    for item in andere_waardering:
        if isinstance(item, str):
            lines.append(f"- {item}")
        elif isinstance(item, dict):
            omschrijving = item.get("omschrijving", "Afwijkende waardering")
            waardering = item.get("waardering") or item.get("type", "")
            termijn = item.get("termijn", "")
            criterium = item.get("criterium", "")

            regel = f"- **{omschrijving}**"

            details = []
            if waardering:
                details.append(f"waardering: {waardering}")
            if termijn:
                details.append(f"termijn: {termijn}")
            if criterium:
                details.append(f"criterium: {criterium}")

            if details:
                regel += " — " + ", ".join(details)

            lines.append(regel)

    return "\n".join(lines)

def render_tiu(tiu):
    if not tiu:
        return "_Geen TiU-specifieke toepassing opgenomen._"

    archiefwet = tiu.get("archiefwet_van_toepassing")
    toepassing = tiu.get("toepassing", "Niet gespecificeerd")

    if archiefwet is True:
        archiefwet_tekst = "Ja"
    elif archiefwet is False:
        archiefwet_tekst = "Nee"
    else:
        archiefwet_tekst = "Onbekend"

    return f"""- **Archiefwet van toepassing bij TiU:** {archiefwet_tekst}
- **Toepassing:** {toepassing}"""

def render_process(proces):
    nummer = proces.get("nummer")
    kernomschrijving = proces.get("kernomschrijving", "Onbekend proces")
    titel = f"Proces {nummer} – {kernomschrijving}"

    return f"""---
title: "{titel}"
procesnummer: {nummer}
waardering: "{proces.get("waardering", {}).get("type", "Niet gespecificeerd") if isinstance(proces.get("waardering"), dict) else proces.get("waardering", "Niet gespecificeerd")}"
---

# {titel}

#
# Kernomschrijving

{value_or_default(kernomschrijving)}

#
# Proces

{value_or_default(proces.get("proces"))}

#
# Actor

{yaml_list(proces.get("actor"))}

#
# Grondslag

{yaml_list(proces.get("grondslag"))}

#
# Informatieobjecten

{yaml_list(proces.get("informatieobjecten"))}

#
# Waardering

{render_waardering(proces.get("waardering"))}

#
# Andere waardering

{render_andere_waardering(proces.get("andere_waardering"))}

#
# Soort waardering

{value_or_default(proces.get("soort_waardering"))}

#
# Toepassing binnen TiU

{render_tiu(proces.get("tiu"))}

#
# Opmerkingen

{value_or_default(proces.get("opmerkingen"))}

---

_Bron: Selectielijst Universiteiten en Universitair Medische Centra 2020. De vastgestelde selectielijst blijft leidend._
"""

def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with INPUT_FILE.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    processen = data.get("processen", [])

    for proces in processen:
        nummer = proces.get("nummer")
        kernomschrijving = proces.get("kernomschrijving", "proces")

        filename = f"{int(nummer):03d}-{slugify(kernomschrijving)}.md"
        output_file = OUTPUT_DIR / filename

        markdown = render_process(proces)

        with output_file.open("w", encoding="utf-8") as f:
            f.write(markdown)

        print(f"Gemaakt: {output_file}")

    print(f"\nKlaar. Aantal Markdown-bestanden: {len(processen)}")

if __name__ == "__main__":
    main()
