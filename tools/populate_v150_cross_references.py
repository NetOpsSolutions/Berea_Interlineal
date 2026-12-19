#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/populate_v150_cross_references.py

Descarga/lee el dataset abierto de OpenBible.info (derivado del Treasury of Scripture Knowledge - TSK),
mapea las abreviaturas OSIS a los 66 book_id canónicos de Berea Interlineal, valida el 100% contra
la tabla `verses` (cero referencias huérfanas), clasifica `relation_scope` y puebla `cross_references`
en `assets/data/logos_k_logos.db`.
"""

import io
import sqlite3
import sys
import zipfile
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "assets" / "data" / "logos_k_logos.db"
CACHE_DIR = Path(r"C:\Users\User\.gemini\antigravity\brain\8bf3339e-7dcc-4e0a-9626-d5f1f8a1e16d\scratch\v145_data")
TSK_URL = "https://a.openbible.info/data/cross-references.zip"

OSIS_TO_BEREA = {
    "Gen": "Gn", "Exod": "Ex", "Lev": "Lv", "Num": "Nm", "Deut": "Dt",
    "Josh": "Jos", "Judg": "Jue", "Ruth": "Rt", "1Sam": "1S", "2Sam": "2S",
    "1Kgs": "1R", "2Kgs": "2R", "1Chr": "1Cr", "2Chr": "2Cr", "Ezra": "Esd",
    "Neh": "Neh", "Esth": "Est", "Job": "Job", "Ps": "Sal", "Prov": "Pr",
    "Eccl": "Ec", "Song": "Cnt", "Isa": "Is", "Jer": "Jer", "Lam": "Lm",
    "Ezek": "Ez", "Dan": "Dn", "Hos": "Os", "Joel": "Jl", "Amos": "Am",
    "Obad": "Abd", "Jonah": "Jon", "Mic": "Mi", "Nah": "Nah", "Hab": "Hab",
    "Zeph": "Sof", "Hag": "Ha", "Zech": "Zac", "Mal": "Mal",
    "Matt": "Mt", "Mark": "Mr", "Luke": "Lc", "John": "Jn", "Acts": "Hch",
    "Rom": "Ro", "1Cor": "1Co", "2Cor": "2Co", "Gal": "Ga", "Eph": "Ef",
    "Phil": "Fil", "Col": "Col", "1Thess": "1Ts", "2Thess": "2Ts",
    "1Tim": "1Ti", "2Tim": "2Ti", "Titus": "Tit", "Phlm": "Flm", "Heb": "He",
    "Jas": "Stg", "1Pet": "1P", "2Pet": "2P", "1John": "1Jn", "2John": "2Jn",
    "3John": "3Jn", "Jude": "Jud", "Rev": "Ap",
}

SYNOPTICS = {"Mt", "Mr", "Lc"}


def load_tsk_lines() -> list[str]:
    cached = CACHE_DIR / "cross-references.zip"
    if cached.exists() and cached.stat().st_size > 10000:
        raw = cached.read_bytes()
    else:
        print(f"[DL] Descargando TSK desde {TSK_URL}...")
        r = requests.get(TSK_URL, timeout=60)
        r.raise_for_status()
        raw = r.content
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        cached.write_bytes(raw)

    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        txt_name = [n for n in z.namelist() if n.endswith(".txt")][0]
        return z.read(txt_name).decode("utf-8").splitlines()


def parse_osis_ref(ref_str: str):
    """Parsea 'Gen.1.1' -> ('Gn', 1, 1) o None."""
    parts = ref_str.strip().split(".")
    if len(parts) != 3:
        return None
    osis_book, ch_s, vs_s = parts
    berea_book = OSIS_TO_BEREA.get(osis_book)
    if not berea_book:
        return None
    try:
        return berea_book, int(ch_s), int(vs_s)
    except ValueError:
        return None


def main():
    if not DB_PATH.exists():
        print(f"[ERROR] No existe {DB_PATH}")
        sys.exit(1)

    lines = load_tsk_lines()
    print(f"[INFO] Líneas TSK leídas: {len(lines):,}")

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # Mapa rápido de versículos válidos y testamento de cada libro
    book_testament = dict(c.execute("SELECT id, testament FROM books").fetchall())
    verse_lookup: dict[tuple[str, int, int], int] = {}
    chapter_max_verse: dict[tuple[str, int], int] = {}

    for vid, bid, ch, vs in c.execute("SELECT id, book_id, chapter, verse FROM verses"):
        verse_lookup[(bid, ch, vs)] = vid
        cur_max = chapter_max_verse.get((bid, ch), 0)
        if vs > cur_max:
            chapter_max_verse[(bid, ch)] = vs

    print(f"[INFO] Versículos indexados en BD: {len(verse_lookup):,}")

    # Recrear tabla cross_references de forma idempotente
    c.execute("DROP TABLE IF EXISTS cross_references")
    c.execute("""
        CREATE TABLE cross_references (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            from_verse_id INTEGER NOT NULL,
            to_book_id TEXT NOT NULL,
            to_chapter INTEGER NOT NULL,
            to_verse_start INTEGER NOT NULL,
            to_verse_end INTEGER NOT NULL,
            votes INTEGER NOT NULL DEFAULT 0,
            relation_scope TEXT NOT NULL DEFAULT 'general',
            FOREIGN KEY (from_verse_id) REFERENCES verses(id)
        )
    """)

    rows_to_insert = []
    seen_keys = set()
    skipped_invalid = 0
    unmapped_books = set()

    for line in lines[1:]:  # Saltar cabecera
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        cols = line.split("\t")
        if len(cols) < 3:
            continue

        from_raw, to_raw, votes_raw = cols[0], cols[1], cols[2]
        try:
            votes = int(votes_raw)
        except ValueError:
            votes = 0

        from_parsed = parse_osis_ref(from_raw)
        if not from_parsed:
            unmapped_books.add(from_raw.split(".")[0])
            skipped_invalid += 1
            continue

        from_vid = verse_lookup.get(from_parsed)
        if from_vid is None:
            skipped_invalid += 1
            continue

        # Target puede ser un versículo único ('Prov.3.19') o rango ('Gen.1.1-Gen.1.3')
        if "-" in to_raw:
            start_str, end_str = to_raw.split("-", 1)
            to_start = parse_osis_ref(start_str)
            to_end = parse_osis_ref(end_str)
            if not to_start:
                skipped_invalid += 1
                continue
            to_book, to_ch, to_vs_start = to_start
            if to_end and to_end[0] == to_book and to_end[1] == to_ch:
                to_vs_end = max(to_vs_start, to_end[2])
            else:
                # Si cruza capítulo, acotar al último versículo del capítulo inicial
                to_vs_end = chapter_max_verse.get((to_book, to_ch), to_vs_start)
        else:
            to_start = parse_osis_ref(to_raw)
            if not to_start:
                skipped_invalid += 1
                continue
            to_book, to_ch, to_vs_start = to_start
            to_vs_end = to_vs_start

        # Validar existencia real del versículo inicial y final en `verses`
        if (to_book, to_ch, to_vs_start) not in verse_lookup:
            skipped_invalid += 1
            continue
        max_v_in_ch = chapter_max_verse.get((to_book, to_ch), to_vs_start)
        if to_vs_end > max_v_in_ch:
            to_vs_end = max_v_in_ch
        if (to_book, to_ch, to_vs_end) not in verse_lookup:
            to_vs_end = to_vs_start

        # Evitar auto-referencias exactas y duplicados
        from_book, from_ch, from_vs = from_parsed
        if from_book == to_book and from_ch == to_ch and to_vs_start == from_vs and to_vs_end == from_vs:
            continue

        dedup_key = (from_vid, to_book, to_ch, to_vs_start, to_vs_end)
        if dedup_key in seen_keys:
            continue
        seen_keys.add(dedup_key)

        # Clasificar relation_scope
        t_from = book_testament.get(from_book, 0)
        t_to = book_testament.get(to_book, 0)
        if t_from != t_to:
            scope = "at_nt"
        elif from_book == to_book:
            scope = "mismo_libro"
        elif from_book in SYNOPTICS and to_book in SYNOPTICS:
            scope = "sinoptico"
        else:
            scope = "general"

        rows_to_insert.append((from_vid, to_book, to_ch, to_vs_start, to_vs_end, votes, scope))

    print(f"[INFO] Insertando {len(rows_to_insert):,} referencias cruzadas válidas...")
    with conn:
        c.executemany(
            """
            INSERT INTO cross_references
                (from_verse_id, to_book_id, to_chapter, to_verse_start, to_verse_end, votes, relation_scope)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            rows_to_insert,
        )
        c.execute(
            "CREATE INDEX IF NOT EXISTS idx_xref_from_votes ON cross_references(from_verse_id, votes DESC)"
        )
        c.execute("ANALYZE cross_references")

    # Auditoría de integridad cero huérfanas
    orphans_from = c.execute(
        "SELECT COUNT(*) FROM cross_references cr LEFT JOIN verses v ON v.id = cr.from_verse_id WHERE v.id IS NULL"
    ).fetchone()[0]
    orphans_to = c.execute(
        """
        SELECT COUNT(*) FROM cross_references cr
        LEFT JOIN verses v ON v.book_id = cr.to_book_id AND v.chapter = cr.to_chapter AND v.verse = cr.to_verse_start
        WHERE v.id IS NULL
        """
    ).fetchone()[0]
    distinct_verses = c.execute("SELECT COUNT(DISTINCT from_verse_id) FROM cross_references").fetchone()[0]
    scopes = c.execute("SELECT relation_scope, COUNT(*) FROM cross_references GROUP BY relation_scope").fetchall()

    print(f"[OK] Referencias insertadas: {len(rows_to_insert):,}")
    print(f"[OK] Versículos con al menos 1 referencia: {distinct_verses:,} / {len(verse_lookup):,}")
    print(f"[OK] Omitidas por no existir en canon base: {skipped_invalid:,}")
    if unmapped_books:
        print(f"[WARN] Libros OSIS no mapeados: {sorted(unmapped_books)}")
    print(f"[OK] Distribución por alcance: {dict(scopes)}")
    print(f"[AUDIT] Huérfanas origen={orphans_from}, Huérfanas destino={orphans_to}")

    conn.close()
    if orphans_from > 0 or orphans_to > 0 or len(rows_to_insert) < 300000:
        print("[ERROR] Auditoría TSK fallida.")
        sys.exit(1)
    print("[EXITO] Módulo 4.1 (Referencias Cruzadas TSK) poblado y verificado al 100%.")


if __name__ == "__main__":
    main()
