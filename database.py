import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "studio.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()

    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS videos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                prompt TEXT NOT NULL,
                style TEXT NOT NULL,
                duration INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                prompt_id TEXT,
                video_path TEXT,
                error TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
    finally:
        conn.close()


def create_video(prompt, style, duration):
    conn = get_connection()

    try:
        cursor = conn.execute("""
            INSERT INTO videos (prompt, style, duration)
            VALUES (?, ?, ?)
        """, (prompt, style, duration))

        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def get_videos():
    conn = get_connection()

    try:
        rows = conn.execute("""
            SELECT * FROM videos
            ORDER BY id DESC
        """).fetchall()

        return [dict(row) for row in rows]
    finally:
        conn.close()


def get_video(video_id):
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM videos WHERE id = ?",
        (video_id,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def update_video_status(video_id, status,
                        prompt_id=None,
                        video_path=None,
                        error=None):
    conn = get_connection()

    conn.execute("""
        UPDATE videos
        SET status = ?,
            prompt_id = COALESCE(?, prompt_id),
            video_path = COALESCE(?, video_path),
            error = ?
        WHERE id = ?
    """, (status, prompt_id, video_path,
          error, video_id))

    conn.commit()
    conn.close()



def delete_video(video_id):
    conn = get_connection()

    cursor = conn.execute(
        "DELETE FROM videos WHERE id = ? AND status IN ('pending', 'failed')",
        (video_id,)
    )

    deleted = cursor.rowcount > 0

    conn.commit()
    conn.close()

    return deleted



def retry_video(video_id):
    conn = get_connection()

    cursor = conn.execute("""
        UPDATE videos
        SET status = 'pending',
            error = NULL,
            prompt_id = NULL,
            video_path = NULL
        WHERE id = ? AND status = 'failed'
    """, (video_id,))

    updated = cursor.rowcount > 0

    conn.commit()
    conn.close()

    return updated

