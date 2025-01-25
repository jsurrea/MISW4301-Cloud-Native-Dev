from datetime import datetime
from sqlalchemy import Column, DateTime
import uuid
from sqlalchemy.dialects.postgresql import UUID
from pytz import timezone
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class Model():

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    createdAt = Column(DateTime)
    updatedAt = Column(DateTime)

    def __init__(self):
        utc = timezone('UTC')
        self.createdAt = datetime.now(utc)
        self.updatedAt = datetime.now(utc)