
from app.db.base import Base
from app.db.database import engine

# Import all models so SQLAlchemy registers their tables
from app.models.document_chunk import DocumentChunk
from app.models.user import User


Base.metadata.create_all(bind=engine)

print("Database tables created successfully!")
