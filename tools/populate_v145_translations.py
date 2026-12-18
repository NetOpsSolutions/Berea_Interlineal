#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/populate_v145_translations.py

Puebla el catálogo `translations` (9 capas comparables) y la tabla `verse_translations`
en `assets/data/logos_k_logos.db` con las 6 traducciones históricas y libres (100% legales y offline):
  - ssee1569 : Biblia del Oso (1569) — Casiodoro de Reina (Dominio Público)
  - rv1602   : Reina-Valera 1602 (del Cántaro) — Cipriano de Valera (Dominio Público)
  - rv1909   : Reina-Valera 1909 (Dominio Público)
  - vbl      : Versión Biblia Libre (VBL, CC BY-SA 4.0)
  - lxx      : Septuaginta (LXX, Antiguo Testamento en griego, Dominio Público)
  - kjv      : King James Version (1769, Dominio Público)

Al final ejecuta VACUUM y ANALYZE para compactar la base de datos.
"""

import json
import re
import sqlite3
import sys
import zipfile
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "assets" / "data" / "logos_k_logos.db"
CACHE_DIR = Path(r"C:\Users\User\.gemini\antigravity\brain\8bf3339e-7dcc-4e0a-9626-d5f1f8a1e16d\scratch\v145_data")

BEREA_BOOKS_ORDER = [
    "Gn", "Ex", "Lv", "Nm", "Dt", "Jos", "Jue", "Rt", "1S", "2S",
    "1R", "2R", "1Cr", "2Cr", "Esd", "Neh", "Est", "Job", "Sal", "Pr",
    "Ec", "Cnt", "Is", "Jer", "Lm", "Ez", "Dn", "Os", "Jl", "Am",
    "Abd", "Jon", "Mi", "Nah", "Hab", "Sof", "Ha", "Zac", "Mal",
    "Mt", "Mr", "Lc", "Jn", "Hch", "Ro", "1Co", "2Co", "Ga", "Ef",
    "Fil", "Col", "1Ts", "2Ts", "1Ti", "2Ti", "Tit", "Flm", "He", "Stg",
    "1P", "2P", "1Jn", "2Jn", "3Jn", "Jud", "Ap",
]

# Mapeo estándar MyBible book_number -> Berea book_id (66 libros)
MYBIBLE_BOOK_NUMS = [
    10, 20, 30, 40, 50, 60, 70, 80, 90, 100,
    110, 120, 130, 140, 150, 160, 190, 220, 230, 240,
    250, 260, 290, 300, 310, 330, 340, 350, 360, 370,
    380, 390, 400, 410, 420, 430, 440, 450, 460,
    470, 480, 490, 500, 510, 520, 530, 540, 550, 560,
    570, 580, 590, 600, 610, 620, 630, 640, 650, 660,
    670, 680, 690, 700, 710, 720, 730,
]
MYBIBLE_TO_BEREA = dict(zip(MYBIBLE_BOOK_NUMS, BEREA_BOOKS_ORDER))

# Mapeo eBible VPL (3 letras) -> Berea book_id
EBIBLE_CODES = [
    "GEN", "EXO", "LEV", "NUM", "DEU", "JOS", "JDG", "RUT", "1SA", "2SA",
    "1KI", "2KI", "1CH", "2CH", "EZR", "NEH", "EST", "JOB", "PSA", "PRO",
    "ECC", "SOL", "ISA", "JER", "LAM", "EZE", "DAN", "HOS", "JOE", "AMO",
    "OBA", "JON", "MIC", "NAH", "HAB", "ZEP", "HAG", "ZEC", "MAL",
    "MAT", "MAR", "LUK", "JOH", "ACT", "ROM", "1CO", "2CO", "GAL", "EPH",
    "PHI", "COL", "1TH", "2TH", "1TI", "2TI", "TIT", "PHM", "HEB", "JAM",
    "1PE", "2PE", "1JO", "2JO", "3JO", "JUD", "REV",
]
EBIBLE_TO_BEREA = dict(zip(EBIBLE_CODES, BEREA_BOOKS_ORDER))
# Variantes usadas en grclxx_vpl
EBIBLE_LXX_EXTRA = {"ESG": "Est", "DNG": "Dn"}

# Mapeo GetBible book nr (1..39) -> Berea OT book_id
GETBIBLE_OT_TO_BEREA = {i + 1: BEREA_BOOKS_ORDER[i] for i in range(39)}

TRANSLATIONS_CATALOG = [
    ("rv60", "Reina-Valera 1960", "RV60", "es", "all", 1, "Base de Berea Interlineal",
     "Texto clásico de referencia en español de la familia Reina-Valera.", 1),
    ("literal", "Literal Interlineal", "LITERAL", "es", "all", 1, "Generado desde léxico interlineal",
     "Traducción directa palabra por palabra desde el texto hebreo (BHS) y griego koiné.", 2),
    ("original", "Texto Original (BHS / Koiné)", "ORIGINAL", "he_gr", "all", 1, "Dominio Público",
     "Lectura limpia del manuscrito original en Hebreo Bíblico (AT, RTL) y Griego Koiné (NT, LTR).", 3),
    ("ssee1569", "Biblia del Oso (1569)", "OSO 1569", "es", "all", 0, "Dominio Público",
     "Primera traducción completa de la Biblia al castellano desde lenguas originales por Casiodoro de Reina (1569).", 4),
    ("rv1602", "Reina-Valera 1602 (del Cántaro)", "RV1602", "es", "all", 0, "Dominio Público",
     "Primera revisión clásica de la Biblia del Oso realizada por Cipriano de Valera en Ámsterdam (1602).", 5),
    ("rv1909", "Reina-Valera 1909", "RV1909", "es", "all", 0, "Dominio Público",
     "Revisión clásica de 1909 de la tradición Reina-Valera para contraste histórico con RV1960.", 6),
    ("vbl", "Versión Biblia Libre (VBL)", "VBL", "es", "all", 0, "CC BY-SA 4.0",
     "Traducción contemporánea, clara y libre en español actual para contrastar pasajes complejos.", 7),
    ("lxx", "Septuaginta (LXX)", "LXX", "gr", "ot", 0, "Dominio Público",
     "Antiguo Testamento en griego koiné (Los Setenta) usado en el siglo I; esencial para rastrear citas del AT en el NT.", 8),
    ("kjv", "King James Version (KJV)", "KJV", "en", "all", 0, "Dominio Público (1769)",
     "Traducción inglesa clásica de 1769; puente directo con las definiciones originales de James Strong (1890).", 9),
]

HTML_TAG_RE = re.compile(r"<[^>]+>")
MULTI_SPACE_RE = re.compile(r"\s+")


def clean_text(raw: str) -> str:
    if not raw:
        return ""
    s = HTML_TAG_RE.sub("", raw)
    s = s.replace("\u00a0", " ")
    s = MULTI_SPACE_RE.sub(" ", s).strip()
    return s


def ensure_file(fname: str, url: str) -> Path:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    p = CACHE_DIR / fname
    if not p.exists() or p.stat().st_size < 10000:
        print(f"[DL] {url} -> {fname}...")
        r = requests.get(url, timeout=60, headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        p.write_bytes(r.content)
    return p


def load_mybible_zip(zip_path: Path) -> dict[tuple[str, int, int], str]:
    result = {}
    with zipfile.ZipFile(zip_path) as z:
        sq_name = [n for n in z.namelist() if n.lower().endswith(".sqlite3")][0]
        extracted = CACHE_DIR / sq_name
        if not extracted.exists():
            extracted.write_bytes(z.read(sq_name))
    conn = sqlite3.connect(extracted)
    for bnum, ch, vs, txt in conn.execute("SELECT book_number, chapter, verse, text FROM verses"):
        bid = MYBIBLE_TO_BEREA.get(bnum)
        if not bid:
            continue
        cleaned = clean_text(txt)
        if cleaned:
            result[(bid, int(ch), int(vs))] = cleaned
    conn.close()
    return result


def load_ebible_vpl(zip_path: Path, extra_map: dict | None = None) -> dict[tuple[str, int, int], str]:
    result = {}
    code_map = dict(EBIBLE_TO_BEREA)
    if extra_map:
        code_map.update(extra_map)
    with zipfile.ZipFile(zip_path) as z:
        vpl_name = [n for n in z.namelist() if n.endswith("_vpl.txt")][0]
        for line in z.read(vpl_name).decode("utf-8-sig").splitlines():
            m = re.match(r"^([A-Z0-9]+)\s+(\d+):(\d+)\s+(.*)$", line)
            if not m:
                continue
            bid = code_map.get(m.group(1))
            if not bid:
                continue
            cleaned = clean_text(m.group(4))
            if cleaned:
                result[(bid, int(m.group(2)), int(m.group(3)))] = cleaned
    return result


def load_lxx_combined(getbible_lxx_path: Path, grclxx_zip_path: Path) -> dict[tuple[str, int, int], str]:
    """Combina GetBible LXX (todos los 39 libros del AT incluyendo Esdras/Nehemías/Daniel)
    y complementa con eBible grclxx si algún versículo puntual faltara."""
    result = load_ebible_vpl(grclxx_zip_path, extra_map=EBIBLE_LXX_EXTRA)
    data = json.loads(getbible_lxx_path.read_text(encoding="utf-8"))
    for book in data.get("books", []):
        bid = GETBIBLE_OT_TO_BEREA.get(book.get("nr"))
        if not bid:
            continue
        for ch_obj in book.get("chapters", []):
            ch_num = int(ch_obj["chapter"])
            for v_obj in ch_obj.get("verses", []):
                v_num = int(v_obj["verse"])
                txt = clean_text(v_obj.get("text", ""))
                if txt:
                    # Preferir GetBible cuando cubre libros completos (ej. Esd, Est, Dn) o falta en eBible
                    if (bid, ch_num, v_num) not in result or bid in ("Esd", "Est", "Dn"):
                        result[(bid, ch_num, v_num)] = txt
    return result


def main():
    if not DB_PATH.exists():
        print(f"[ERROR] No existe {DB_PATH}")
        sys.exit(1)

    bdo_zip = ensure_file("ph4_bdo1569.zip", "https://www.ph4.org/_dl.php?back=bbl&a=BDO%271569&b=mybible&c")
    rva_zip = ensure_file("ph4_rva1602.zip", "https://www.ph4.org/_dl.php?back=bbl&a=RVA%271602&b=mybible&c")
    rv09_zip = ensure_file("spaRV1909_vpl.zip", "https://ebible.org/Scriptures/spaRV1909_vpl.zip")
    vbl_zip = ensure_file("spavbl_vpl.zip", "https://ebible.org/Scriptures/spavbl_vpl.zip")
    lxx_json = ensure_file("getbible_lxx.json", "https://api.getbible.net/v2/lxx.json")
    lxx_zip = ensure_file("grclxx_vpl.zip", "https://ebible.org/Scriptures/grclxx_vpl.zip")
    kjv_zip = ensure_file("eng-kjv2006_vpl.zip", "https://ebible.org/Scriptures/eng-kjv2006_vpl.zip")

    print("[INFO] Cargando textos de las 6 traducciones...")
    datasets = {
        "ssee1569": load_mybible_zip(bdo_zip),
        "rv1602": load_mybible_zip(rva_zip),
        "rv1909": load_ebible_vpl(rv09_zip),
        "vbl": load_ebible_vpl(vbl_zip),
        "lxx": load_lxx_combined(lxx_json, lxx_zip),
        "kjv": load_ebible_vpl(kjv_zip),
    }

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # Mapa de versículos canónicos en Berea
    verse_rows = c.execute(
        """
        SELECT v.id, v.book_id, v.chapter, v.verse, b.testament
        FROM verses v
        JOIN books b ON b.id = v.book_id
        ORDER BY v.id
        """
    ).fetchall()
    total_verses = len(verse_rows)
    ot_verses = sum(1 for r in verse_rows if r[4] == 1)
    print(f"[INFO] Versículos base Berea: {total_verses:,} (AT={ot_verses:,}, NT={total_verses - ot_verses:,})")

    # Recrear tablas de traducciones de forma idempotente
    c.execute("DROP TABLE IF EXISTS verse_translations")
    c.execute("DROP TABLE IF EXISTS translations")

    c.execute("""
        CREATE TABLE translations (
            code TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            short_name TEXT NOT NULL,
            language TEXT NOT NULL,
            scope TEXT NOT NULL DEFAULT 'all',
            is_virtual INTEGER NOT NULL DEFAULT 0,
            license TEXT NOT NULL DEFAULT '',
            description TEXT NOT NULL DEFAULT '',
            sort_order INTEGER NOT NULL DEFAULT 0
        )
    """)

    c.execute("""
        CREATE TABLE verse_translations (
            verse_id INTEGER NOT NULL,
            translation_code TEXT NOT NULL,
            text TEXT NOT NULL,
            PRIMARY KEY (verse_id, translation_code),
            FOREIGN KEY (verse_id) REFERENCES verses(id),
            FOREIGN KEY (translation_code) REFERENCES translations(code)
        )
    """)

    with conn:
        c.executemany(
            """
            INSERT INTO translations
                (code, name, short_name, language, scope, is_virtual, license, description, sort_order)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            TRANSLATIONS_CATALOG,
        )

        for code, verse_map in datasets.items():
            is_ot_only = (code == "lxx")
            batch = []
            matched = 0
            expected = ot_verses if is_ot_only else total_verses
            for vid, bid, ch, vs, testament in verse_rows:
                if is_ot_only and testament != 1:
                    continue
                txt = verse_map.get((bid, ch, vs))
                if txt:
                    batch.append((vid, code, txt))
                    matched += 1
            c.executemany(
                "INSERT INTO verse_translations (verse_id, translation_code, text) VALUES (?, ?, ?)",
                batch,
            )
            pct = (matched / expected * 100.0) if expected else 0.0
            print(f"  -> {code:10s}: {matched:,} / {expected:,} versículos ({pct:.2f}%)")

        c.execute(
            "CREATE INDEX IF NOT EXISTS idx_vtrans_code_verse ON verse_translations(translation_code, verse_id)"
        )

    print("[INFO] Ejecutando ANALYZE y VACUUM para compactar logos_k_logos.db...")
    c.execute("ANALYZE")
    conn.commit()
    c.execute("VACUUM")
    conn.close()

    size_mb = DB_PATH.stat().st_size / (1024 * 1024)
    print(f"[EXITO] Traducciones pobladas y BD compactada: {size_mb:.2f} MB")


if __name__ == "__main__":
    main()
