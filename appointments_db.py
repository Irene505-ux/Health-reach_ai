from datetime import datetime, timezone
import db


def init_appointments_table() -> None:
    with db.get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS appointments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                doctor_name TEXT NOT NULL,
                specialty TEXT NOT NULL,
                hospital TEXT NOT NULL,
                area TEXT NOT NULL,
                visit_mode TEXT NOT NULL,
                scheduled_slot TEXT NOT NULL,
                reason_note TEXT NOT NULL DEFAULT '',
                status TEXT NOT NULL DEFAULT 'Pending',
                clinical_summary TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


def ensure_sample_past_appointments(username: str) -> None:
    init_appointments_table()
    clean_user = (username or "guest").strip().lower() or "guest"
    with db.get_connection() as conn:
        existing = conn.execute(
            "SELECT COUNT(*) AS cnt FROM appointments WHERE username = ?",
            (clean_user,),
        ).fetchone()
        if existing and existing["cnt"] > 0:
            return

        now = datetime.now(timezone.utc).isoformat()
        samples = [
            (
                clean_user,
                "Dr. Folake Adeyemi, FWACP",
                "Cardiology",
                "Lagoon Hospitals, Ikeja",
                "Ikeja",
                "In-Person Clinic Visit",
                "Nov 18, 2026 • 10:30 AM",
                "Routine blood pressure & ECG checkup",
                "Completed",
                "Vitals normal (BP 118/76 mmHg). Resting ECG clear; continue hydration and routine follow-up in 6 months.",
                now,
            ),
            (
                clean_user,
                "Dr. Tunde Bakare, MWACS",
                "Dermatology",
                "St. Nicholas Hospital, Lagos Island",
                "Lagos Island",
                "Video / Telehealth",
                "Oct 29, 2026 • 3:00 PM",
                "Skin rash & irritation review",
                "Completed",
                "Mild contact dermatitis resolved with prescribed barrier cream and gentle cleanser.",
                now,
            ),
        ]
        conn.executemany(
            """
            INSERT INTO appointments (
                username, doctor_name, specialty, hospital, area,
                visit_mode, scheduled_slot, reason_note, status, clinical_summary, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            samples,
        )
        conn.commit()


def create_appointment(
    username: str,
    doctor_name: str,
    specialty: str,
    hospital: str,
    area: str,
    visit_mode: str,
    scheduled_slot: str,
    reason_note: str = "",
) -> int:
    clean_user = (username or "guest").strip().lower() or "guest"
    ensure_sample_past_appointments(clean_user)
    now = datetime.now(timezone.utc).isoformat()
    with db.get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO appointments (
                username, doctor_name, specialty, hospital, area,
                visit_mode, scheduled_slot, reason_note, status, clinical_summary, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Pending', '', ?)
            """,
            (
                clean_user,
                doctor_name,
                specialty,
                hospital,
                area,
                visit_mode,
                scheduled_slot,
                reason_note.strip(),
                now,
            ),
        )
        conn.commit()
        return int(cur.lastrowid)


def get_appointments(username: str) -> list[dict]:
    clean_user = (username or "guest").strip().lower() or "guest"
    ensure_sample_past_appointments(clean_user)
    with db.get_connection() as conn:
        rows = conn.execute(
            """
            SELECT * FROM appointments
            WHERE username = ?
            ORDER BY id DESC
            """,
            (clean_user,),
        ).fetchall()
        return [dict(r) for r in rows]


def get_pending_count(username: str) -> int:
    clean_user = (username or "guest").strip().lower() or "guest"
    ensure_sample_past_appointments(clean_user)
    with db.get_connection() as conn:
        row = conn.execute(
            "SELECT COUNT(*) AS cnt FROM appointments WHERE username = ? AND status = 'Pending'",
            (clean_user,),
        ).fetchone()
        return int(row["cnt"]) if row else 0


def cancel_appointment(appointment_id: int, username: str) -> None:
    clean_user = (username or "guest").strip().lower() or "guest"
    init_appointments_table()
    with db.get_connection() as conn:
        conn.execute(
            """
            UPDATE appointments
            SET status = 'Cancelled'
            WHERE id = ? AND username = ? AND status = 'Pending'
            """,
            (appointment_id, clean_user),
        )
        conn.commit()


def complete_appointment(appointment_id: int, username: str) -> None:
    clean_user = (username or "guest").strip().lower() or "guest"
    init_appointments_table()
    with db.get_connection() as conn:
        conn.execute(
            """
            UPDATE appointments
            SET status = 'Completed',
                clinical_summary = CASE
                    WHEN clinical_summary = '' THEN 'Consultation completed via HealthReach.AI. Follow-up care plan recorded.'
                    ELSE clinical_summary
                END
            WHERE id = ? AND username = ? AND status = 'Pending'
            """,
            (appointment_id, clean_user),
        )
        conn.commit()