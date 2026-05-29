from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Integer, String, Table, ForeignKey
from sqlalchemy.orm import relationship

Base = declarative_base()

device_tag = Table(
    'device_tag', Base.metadata,
    Column('device_id', Integer, ForeignKey('devices.id'), primary_key=True),
    Column('tag_id', Integer, ForeignKey('tags.id'), primary_key=True)
)

class Device(Base):
    __tablename__ = 'devices'
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    tenant_id = Column(String, nullable=True)
    tags = relationship('Tag', secondary=device_tag, back_populates='devices')

class Tag(Base):
    __tablename__ = 'tags'
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False, index=True)
    devices = relationship('Device', secondary=device_tag, back_populates='tags')


def normalize_tag(tag: str) -> str:
    return tag.strip().lower()
