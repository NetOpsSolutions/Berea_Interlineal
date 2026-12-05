#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
populate_v140_enciclopedia.py
Genera y puebla las tablas `biblical_authors` (35 escritores enriquecidos)
y `book_summaries` (66 libros canónicos enriquecidos) en assets/data/logos_k_logos.db
para Berea Interlineal v1.4.0.
"""

import os
import shutil
import sqlite3
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from v140_authors_data import AUTHORS_DATA
from v140_books_ot_data import BOOKS_OT_DATA
from v140_books_nt_data import BOOKS_NT_DATA

DB_PATH = "assets/data/logos_k_logos.db"
BACKUP_PATH = "assets/data/logos_k_logos.db.bak"


def main():
    if not os.path.exists(DB_PATH):
        raise FileNotFoundError(f"No se encontró la base de datos en {DB_PATH}")

    if not os.path.exists(BACKUP_PATH):
        print(f"[INFO] Creando respaldo de la base de datos en {BACKUP_PATH}...")
        shutil.copyfile(DB_PATH, BACKUP_PATH)
    else:
        print(f"[INFO] Respaldo ya existe en {BACKUP_PATH}.")

    summaries_data = BOOKS_OT_DATA + BOOKS_NT_DATA
    assert len(AUTHORS_DATA) == 35, f"Se esperaban 35 autores, hay {len(AUTHORS_DATA)}"
    assert len(summaries_data) == 66, f"Se esperaban 66 libros, hay {len(summaries_data)}"

    author_ids = {a[0] for a in AUTHORS_DATA}
    for s in summaries_data:
        assert s[4] in author_ids, f"author_id inválido {s[4]} en libro {s[1]}"

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Normalizar Hageo si era 'Hag' en books para coincidir con verses y BookCatalog ('Ha')
    cur.execute("UPDATE books SET id = 'Ha' WHERE id = 'Hag'")

    # Crear tablas si no existen
    cur.execute("""
    CREATE TABLE IF NOT EXISTS biblical_authors (
        author_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name_es TEXT NOT NULL,
        name_original TEXT NOT NULL,
        strong_code TEXT,
        era TEXT NOT NULL,
        occupation TEXT NOT NULL,
        calling_verse TEXT NOT NULL,
        biography TEXT NOT NULL
    );
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS book_summaries (
        book_id INTEGER PRIMARY KEY,
        book_code TEXT NOT NULL,
        testament TEXT NOT NULL,
        category TEXT NOT NULL,
        author_id INTEGER NOT NULL,
        recipients TEXT NOT NULL,
        date_written TEXT NOT NULL,
        historical_context TEXT NOT NULL,
        key_themes TEXT NOT NULL,
        key_verse_ref TEXT NOT NULL,
        practical_application TEXT NOT NULL,
        FOREIGN KEY (author_id) REFERENCES biblical_authors(author_id)
    );
    """)

    cur.execute("CREATE INDEX IF NOT EXISTS idx_summaries_testament ON book_summaries(testament);")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_summaries_category ON book_summaries(category);")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_summaries_code ON book_summaries(book_code);")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_authors_name ON biblical_authors(name_es);")

    # Inserción idempotente limpia
    cur.execute("DELETE FROM book_summaries")
    cur.execute("DELETE FROM biblical_authors")
    cur.execute("DELETE FROM sqlite_sequence WHERE name IN ('biblical_authors', 'book_summaries')")

    print(f"[INFO] Insertando {len(AUTHORS_DATA)} Escritores Bíblicos enriquecidos...")
    cur.executemany("""
    INSERT INTO biblical_authors (
        author_id, name_es, name_original, strong_code, era, occupation, calling_verse, biography
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, AUTHORS_DATA)

    print(f"[INFO] Insertando {len(summaries_data)} Fichas Técnicas de Libros Canónicos enriquecidas...")
    cur.executemany("""
    INSERT INTO book_summaries (
        book_id, book_code, testament, category, author_id,
        recipients, date_written, historical_context, key_themes, key_verse_ref, practical_application
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, summaries_data)

    conn.commit()

    # Validaciones rigurosas
    n_authors = cur.execute("SELECT count(*) FROM biblical_authors").fetchone()[0]
    n_summaries = cur.execute("SELECT count(*) FROM book_summaries").fetchone()[0]
    bio_lens = [len(r[0]) for r in cur.execute("SELECT biography FROM biblical_authors").fetchall()]
    sum_lens = [
        len(r[0]) + len(r[1]) + len(r[2])
        for r in cur.execute(
            "SELECT historical_context, key_themes, practical_application FROM book_summaries"
        ).fetchall()
    ]

    print(f"[EXITO] Autores insertados: {n_authors} (biografía min={min(bio_lens)}, prom={sum(bio_lens)//len(bio_lens)}, max={max(bio_lens)} chars)")
    print(f"[EXITO] Fichas de libros insertadas: {n_summaries} (contenido min={min(sum_lens)}, prom={sum(sum_lens)//len(sum_lens)}, max={max(sum_lens)} chars)")

    # Verificar que todos los 66 libros enlazan correctamente con `books` y `biblical_authors`
    cur.execute("""
    SELECT s.book_id, s.book_code, b.id, b.name, a.name_es, s.key_verse_ref
    FROM book_summaries s
    LEFT JOIN books b ON b.rowid = s.book_id
    LEFT JOIN biblical_authors a ON a.author_id = s.author_id
    ORDER BY s.book_id
    """)
    all_rows = cur.fetchall()
    mismatches = [r for r in all_rows if r[1] != r[2] or r[3] is None or r[4] is None]
    if mismatches:
        print(f"[ERROR] Inconsistencias detectadas: {mismatches}")
        conn.close()
        sys.exit(1)

    print("[VERIFICACION] Libros históricos corregidos (1R–Est y Mal):")
    for r in all_rows:
        if r[0] in (11, 12, 13, 14, 15, 16, 17, 39):
            print(f"  #{r[0]} [{r[1]}] {r[3]} -> Autor: {r[4]} (Clave: {r[5]})")

    conn.close()
    print("[FIN] Base de datos enriquecida y verificada al 100%.")


if __name__ == "__main__":
    main()
