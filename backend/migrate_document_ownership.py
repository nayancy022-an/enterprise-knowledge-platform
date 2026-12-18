
from sqlalchemy import text

from app.db.database import engine


def migrate_document_ownership():
    with engine.begin() as db:

        # Step 1: Verify the existing owner
        users = db.execute(
            text("SELECT id FROM users ORDER BY id")
        ).scalars().all()

        if len(users) != 1 or users[0] != 1:
            raise RuntimeError(
                "Migration stopped: expected exactly one user with ID 1."
            )

        # Step 2: Ensure migration has not already run
        columns = db.execute(
            text("""
                SELECT column_name
                FROM information_schema.columns
                WHERE table_name = 'document_chunks'
                  AND table_schema = 'public'
            """)
        ).scalars().all()

        if "user_id" in columns:
            raise RuntimeError(
                "Migration stopped: user_id column already exists."
            )

        # Step 3: Add nullable ownership column
        db.execute(text("""
            ALTER TABLE document_chunks
            ADD COLUMN user_id INTEGER
        """))

        # Step 4: Assign existing chunks to user ID 1
        db.execute(text("""
            UPDATE document_chunks
            SET user_id = 1
        """))

        # Step 5: Add foreign key
        db.execute(text("""
            ALTER TABLE document_chunks
            ADD CONSTRAINT fk_document_chunks_user_id_users
            FOREIGN KEY (user_id)
            REFERENCES users(id)
            ON DELETE CASCADE
        """))

        # Step 6: Make ownership mandatory
        db.execute(text("""
            ALTER TABLE document_chunks
            ALTER COLUMN user_id SET NOT NULL
        """))

        # Step 7: Create index
        db.execute(text("""
            CREATE INDEX ix_document_chunks_user_id
            ON document_chunks(user_id)
        """))

        # Step 8: Verify migrated records
        result = db.execute(text("""
            SELECT user_id, COUNT(*)
            FROM document_chunks
            GROUP BY user_id
        """)).all()

        print("Document ownership migration successful!")
        print("Ownership summary:", result)


if __name__ == "__main__":
    migrate_document_ownership()
