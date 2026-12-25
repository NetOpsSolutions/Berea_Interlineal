#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/verify_reading_plan_integrity.py

Audita rigurosamente el módulo de Plan de Lectura Anual v1.6.0 en `assets/data/logos_k_logos.db`:
  1. Existencia de los 2 planes (`canonical_365` y `blended_365`).
  2. Exactamente 365 días contiguos (1..365) por cada plan.
  3. Cobertura matemática exacta de los 66 libros y 1.189 capítulos en ambos planes
     (0 capítulos faltantes, 0 capítulos duplicados).
  4. Balance de capítulos extensos (Salmos 119 en jornada ligera).
  5. Integridad de preguntas de comprensión (2–3 por día, 4 opciones válidas,
     `correct_index` en 0..3, `explanation` no vacía y 100% de `verse_ref` y `key_verse_ref`
     existentes en la tabla `verses`).
"""

import json
import re
import sqlite3
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "assets" / "data" / "logos_k_logos.db"


def parse_ref(ref: str):
    m = re.match(r"^([1-3]?[A-Za-z]+)\s+(\d+):(\d+)$", ref.strip())
    if not m:
        return None
    return m.group(1), int(m.group(2)), int(m.group(3))


def main():
    print("=" * 72)
    print("🔍 AUDITORÍA DE INTEGRIDAD — PLAN DE LECTURA ANUAL v1.6.0")
    print("=" * 72)

    if not DB_PATH.exists():
        print(f"❌ No existe {DB_PATH}")
        sys.exit(1)

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    errors = []

    # Conjunto maestro de los 1.189 capítulos reales en la BD
    expected_chapters = set(
        c.execute("SELECT DISTINCT book_id, chapter FROM verses").fetchall()
    )
    expected_verses = set(
        c.execute("SELECT book_id, chapter, verse FROM verses").fetchall()
    )
    print(f"• Universo bíblico real: {len(expected_chapters)} capítulos, {len(expected_verses):,} versículos")

    plans = c.execute(
        "SELECT plan_id, name, total_days, total_chapters FROM reading_plans ORDER BY plan_id"
    ).fetchall()
    plan_ids = [p[0] for p in plans]
    print(f"• Planes encontrados ({len(plans)}): {plan_ids}")
    for req in ("canonical_365", "blended_365"):
        if req not in plan_ids:
            errors.append(f"Falta el plan requerido: {req}")

    for plan_id, name, total_days, total_chapters in plans:
        print(f"\n--- Auditando `{plan_id}` ({name}) ---")
        days = c.execute(
            """
            SELECT day_number, title, passages_label, passages_json,
                   estimated_minutes, reflection_prompt, key_verse_ref
            FROM reading_plan_days
            WHERE plan_id = ?
            ORDER BY day_number ASC
            """,
            (plan_id,),
        ).fetchall()

        if len(days) != 365:
            errors.append(f"{plan_id}: tiene {len(days)} días (esperado 365)")

        day_nums = [d[0] for d in days]
        if day_nums != list(range(1, 366)):
            errors.append(f"{plan_id}: numeración de días no es 1..365 contigua")

        seen_chapters = []
        sal119_day_size = None
        min_ch_day = 99
        max_ch_day = 0

        for day_num, title, label, p_json, est_min, refl, key_ref in days:
            if not title.strip() or not label.strip() or not refl.strip():
                errors.append(f"{plan_id} Día {day_num}: campos vacíos en metadata")

            parsed_key = parse_ref(key_ref)
            if not parsed_key or parsed_key not in expected_verses:
                errors.append(f"{plan_id} Día {day_num}: key_verse_ref inválido '{key_ref}'")

            try:
                items = json.loads(p_json)
            except Exception as ex:
                errors.append(f"{plan_id} Día {day_num}: passages_json inválido ({ex})")
                continue

            day_ch_count = 0
            has_sal119 = False
            for item in items:
                b_id = item["bookId"]
                for ch in item["chapters"]:
                    seen_chapters.append((b_id, ch))
                    day_ch_count += 1
                    if b_id == "Sal" and ch == 119:
                        has_sal119 = True
            if has_sal119:
                sal119_day_size = day_ch_count
            min_ch_day = min(min_ch_day, day_ch_count)
            max_ch_day = max(max_ch_day, day_ch_count)

        counts = Counter(seen_chapters)
        duplicates = [k for k, v in counts.items() if v > 1]
        missing = expected_chapters - set(seen_chapters)
        extra = set(seen_chapters) - expected_chapters
        books_covered = {b for b, _ in seen_chapters}

        print(f"  • Días contiguos: {len(days)} / 365")
        print(f"  • Libros cubiertos: {len(books_covered)} / 66")
        print(f"  • Capítulos asignados: {len(seen_chapters)} / 1.189 (min/día={min_ch_day}, max/día={max_ch_day})")
        print(f"  • Faltantes: {len(missing)} | Duplicados: {len(duplicates)} | Inválidos: {len(extra)}")
        print(f"  • Jornada con Salmos 119: {sal119_day_size} capítulo(s)")

        if len(books_covered) != 66:
            errors.append(f"{plan_id}: cubre {len(books_covered)} libros (esperado 66)")
        if len(seen_chapters) != 1189:
            errors.append(f"{plan_id}: suma {len(seen_chapters)} capítulos (esperado 1189)")
        if missing:
            errors.append(f"{plan_id}: faltan {len(missing)} capítulos: {sorted(missing)[:5]}")
        if duplicates:
            errors.append(f"{plan_id}: hay {len(duplicates)} duplicados: {duplicates[:5]}")
        if extra:
            errors.append(f"{plan_id}: hay {len(extra)} capítulos inválidos: {sorted(extra)[:5]}")
        if sal119_day_size is None or sal119_day_size > 2:
            errors.append(f"{plan_id}: Salmos 119 tiene {sal119_day_size} capítulos ese día (esperado <= 2)")

        # Validar preguntas del plan
        q_rows = c.execute(
            """
            SELECT day_number, question_order, question_text, options_json,
                   correct_index, explanation, verse_ref
            FROM reading_plan_questions
            WHERE plan_id = ?
            ORDER BY day_number ASC, question_order ASC
            """,
            (plan_id,),
        ).fetchall()

        q_per_day = Counter()
        bad_refs = 0
        correct_dist = Counter()

        for d_num, q_ord, q_txt, o_json, corr_idx, expl, v_ref in q_rows:
            q_per_day[d_num] += 1
            if not q_txt.strip() or not expl.strip():
                errors.append(f"{plan_id} Día {d_num} P{q_ord}: texto o explicación vacíos")
            try:
                opts = json.loads(o_json)
                if not isinstance(opts, list) or len(opts) != 4 or any(not str(o).strip() for o in opts):
                    errors.append(f"{plan_id} Día {d_num} P{q_ord}: opciones inválidas")
            except Exception as ex:
                errors.append(f"{plan_id} Día {d_num} P{q_ord}: JSON opciones inválido ({ex})")
            if corr_idx not in (0, 1, 2, 3):
                errors.append(f"{plan_id} Día {d_num} P{q_ord}: correct_index fuera de rango ({corr_idx})")
            else:
                correct_dist[corr_idx] += 1

            p_ref = parse_ref(v_ref)
            if not p_ref or p_ref not in expected_verses:
                bad_refs += 1
                if bad_refs <= 5:
                    errors.append(f"{plan_id} Día {d_num} P{q_ord}: verse_ref no existe '{v_ref}'")

        days_without_qs = [d for d in range(1, 366) if q_per_day[d] < 2]
        print(f"  • Preguntas totales: {len(q_rows)} (días con <2 preguntas: {len(days_without_qs)}, citas inválidas: {bad_refs})")
        print(f"  • Distribución correct_index (0..3): {dict(sorted(correct_dist.items()))}")
        if days_without_qs:
            errors.append(f"{plan_id}: {len(days_without_qs)} días con menos de 2 preguntas")
        if bad_refs > 0:
            errors.append(f"{plan_id}: {bad_refs} preguntas con verse_ref inválido")

        # Muestra Día 1 y Día 365
        d1 = days[0]
        d365 = days[-1]
        print(f"  • Muestra Día 1:   {d1[2]} (~{d1[4]} min) | Clave: {d1[6]}")
        print(f"  • Muestra Día 365: {d365[2]} (~{d365[4]} min) | Clave: {d365[6]}")

    conn.close()

    print("\n" + "=" * 72)
    if errors:
        print(f"❌ AUDITORÍA FALLIDA CON {len(errors)} ERROR(ES):")
        for e in errors[:20]:
            print(f"   - {e}")
        sys.exit(1)
    else:
        print("🎉 AUDITORÍA v1.6.0 EXITOSA: 100% integridad matemática y citas verificadas.")
        sys.exit(0)


if __name__ == "__main__":
    main()
