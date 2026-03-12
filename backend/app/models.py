from sqlalchemy import Column,Integer,String,Float,DateTime
from datetime import datetime
from .database import Base

class WishlistItem(Base):

    __tablename__ = "wishlist"

    id = Column(Integer,primary_key=True,index=True)

    name = Column(String)

    price = Column(Float)

    created_at = Column(DateTime,default=datetime.utcnow)