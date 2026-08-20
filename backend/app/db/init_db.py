import logging
from app.db.session import engine
from app.db.base import Base
# Import all models to ensure they are registered with Base metadata
from app.models.domain import Repository, Issue, AgentRun

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def init_db():
    logger.info("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    logger.info("Database initialized successfully.")

if __name__ == "__main__":
    init_db()
