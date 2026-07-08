from sqlalchemy import Column, BigInteger, String, Text, DateTime
from sqlalchemy.sql import func
from database import Base

class URL(Base):
    __tablename__="urls"

    id = Column(BigInteger, primary_key=True, index=True)
    short_code = Column(String(10), unique=True, index=True, nullable=True)
    long_url= Column(Text, nullable=False)
    created_at= Column(DateTime(timezone=True),server_default=func.now())
