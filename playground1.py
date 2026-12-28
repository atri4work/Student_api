"""
python will interact with postgres directly without any fastapi routes or endpoint
in order to learn as begginer
"""

import os
from dotenv import load_dotenv
from sqlalchemy import create_engine,text,Column, String, Integer
from sqlalchemy.orm import DeclarativeBase, sessionmaker
#step 1- Get the URL from the .env file
load_dotenv()
DATABASE_URL = os.getenv('DATABASE_URL')
# print(DATABASE_URL)

# #Step-2- Engine = the road to the db
engine = create_engine(DATABASE_URL) # type: ignore
with engine.connect() as conn:
    version = conn.execute(text("SELECT version()")).scalar()
    # print(f"Connected to {(version or 'unknown').split(',')[0]}")
    print(f"Connected to {version.split(',')[0]}") # type: ignore
    #.all() -> every row
    #.first() -> only the first row
    #.scalar() -> only the first value of the first row
"""
DeclarativeBase is the parent class from SQLAlchemy tha trn a normal python class
into a database table

Declarative : You declare(describe) what a table looks like
Base        : It's the Parent class everything else built on top of this
"""
class Base(DeclarativeBase):
    pass

class Student(Base):
    __tablename__ = "students_records"
    id     = Column(String, primary_key=True)
    name   = Column(String(50), nullable=False)
    age    = Column(Integer, nullable=False)
    course = Column(String(50), nullable=False)
    marks  = Column(Integer, nullable=False)
    email  = Column(String, unique=True, nullable=True)


#bind = engine -> every session travels to this road
Base.metadata.create_all(bind=engine)
#print("Table ready...")

#step 4: Session = One Visit, Open, do work, commit, close
SessionLocal = sessionmaker(bind=engine)

# db = SessionLocal()

# if db.get(Student, "S001") is None:
#     db.add(Student(
#         id="S001",
#         name="Atri Mishra",
#         age=24,
#         course= "Python",
#         marks=80,
#         email="Atri@gmail.com"
#     ))
#     db.commit()

#Read it Back
# for i in db.query(Student).all():
#     print(i.id,i.name,i.metadata,i.__tablename__)

#Update
# atri = db.get(Student,"S001")
# print(atri.marks) # type: ignore
# atri.marks = 90    # type: ignore
# db.commit()
# print(atri.marks) # type: ignore

