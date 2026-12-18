
import os
import subprocess
from pathlib import Path

from app.db.database import engine


def backup_database():
    database_url = engine.url

    backup_path = (
        Path.home() / "Desktop" / "enterprise_knowledge_backup.dump"
    )

    pg_dump_path = (
        r"C:\Program Files\PostgreSQL\18\bin\pg_dump.exe"
    )

    environment = os.environ.copy()
    environment["PGPASSWORD"] = database_url.password or ""

    command = [
        pg_dump_path,
        "-U", database_url.username,
        "-h", database_url.host,
        "-p", str(database_url.port or 5432),
        "-d", database_url.database,
        "-F", "c",
        "-f", str(backup_path)
    ]

    try:
        subprocess.run(
            command,
            env=environment,
            check=True
        )

        print("Database backup created successfully!")
        print(f"Backup location: {backup_path}")
        print(f"Backup size: {backup_path.stat().st_size} bytes")

    except subprocess.CalledProcessError:
        print("Backup failed. Check PostgreSQL connection and permissions.")

    finally:
        environment.pop("PGPASSWORD", None)


if __name__ == "__main__":
    backup_database()
