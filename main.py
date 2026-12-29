from pydantic import BaseModel,Field,EmailStr,field_validator,computed_field,ConfigDict
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, HTTPException, Query ,Path ,Depends 
from typing import Annotated,Optional
from playground1 import Student,SessionLocal
from sqlalchemy.orm import Session

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)
class StudentCreate(BaseModel):

    id     : Annotated[str, Field(...,description="id of the student",examples=["S001"])]
    name   : Annotated[str, Field(...,min_length=2,max_length=50,description="name of the student",examples=["Atri Mshra"])]
    age    : Annotated[int, Field(...,gt=0,le=100,description="age of the student",examples=["24"])]
    email  : Annotated[EmailStr, Field(...,description="email of the student",examples=["Atri@gmail.com"])]
    course : Annotated[str, Field(...,max_length=50,description="course of the student",examples=["Btech"])]
    marks  : Annotated[int, Field(...,ge=0,le=100,description="marks of the student",examples=[80])]
    
    @field_validator("name")
    @classmethod
    def check_name(cls, value):
        if not value.replace(" ","").isalpha(): # .isalpha() checks if there is any other character than alphabetic letter if yes then it gives false
            raise ValueError("Name must contain only letters and spaces")
        
        return value.title() #Varun verma -> Varun Verma

class StutdentUpdate(BaseModel):
    name   : Annotated[Optional[str], Field(None,min_length=2,max_length=50,description="name of the student",examples=["Atri Mshra"])]
    age    : Annotated[Optional[int], Field(None,gt=0,le=100,description="age of the student",examples=["24"])]
    email  : Annotated[Optional[EmailStr], Field(None,description="email of the student",examples=["Atri@gmail.com"])]
    course : Annotated[Optional[str], Field(None,max_length=50,description="course of the student",examples=["Btech"])]
    marks  : Annotated[Optional[int], Field(None,ge=0,le=100,description="marks of the student",examples=[80])]

    @field_validator("name")
    @classmethod
    def check_name(cls, value):
        if not value.replace(" ","").isalpha(): # .isalpha() checks if there is any other character than alphabetic letter if yes then it gives false
            raise ValueError("Name must contain only letters and spaces")
        
        return value.title() #Varun verma -> Varun Verma

#opens a session , pauses at yield while the endpoint does its work
#and once the endpoint is completed it's work session gets closed
def get_db():
    db = SessionLocal()
    try:
        yield db

    finally:
        db.close()


#Pydantic schemas for output (StudentResponse, StudentPage, Message)
class StudentResponse(StudentCreate):
    model_config = ConfigDict(from_attributes=True)

    @computed_field
    @property
    
    def grade(self) -> str:
        if self.marks >=90:
            return "A+"
        elif self.marks >=80:
            return "A"
        elif self.marks >=70:
            return "B"
        elif self.marks >=60:
            return "C"
        else:
            return "F"


## get one student 
## Depends(get_db) means : "before running this endpoint, run the get_db() function 
# and give me what it returns.""

@app.get("/student/{student_id}",response_model=StudentResponse,tags=["GET ROUTE"])
def get_student(
       student_id : str = Path(...,description="the Id of the student") ,
       db  : Session = Depends(get_db)
):
    student = db.get(Student, student_id)
    if student is None:
        raise HTTPException(status_code=404,detail=f"Student with the ID : {student_id} not found")
    return student


"""-------------------------------------------------------------------------------------------------------------------"""
from sqlalchemy.exc import IntegrityError

#POST - create a student 
@app.post("/CreateStudent",response_model= StudentResponse, status_code=201,tags=["POST ROUTE"])
def create_student(student : StudentCreate,
                   db  : Session = Depends(get_db) ):

    if db.get(Student, student.id) is not None:
        raise HTTPException(status_code=409, detail=f"Student with the ID : {student.id} already exists")

    new_student = Student(**student.model_dump())
    db.add(new_student)
    try:
      db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400,detail=f"email for {student.email} already exist ")
    
    db.refresh(new_student)
    return new_student

"""---------------------------------------------------------------------------------------------------------------------------"""
#PUT - Update the student details
@app.put("/UpdateStudent/{student_id}",tags=["PUT ROUTE"])
def update_student( student : StutdentUpdate,
                    student_id : str = Path(...,description="Id of the student"),
                    db : Session = Depends(get_db) ):
    
    student_original = db.get(Student,student_id)
    if student is None:
        raise HTTPException(status_code=404,detail=f"Student Id : {student_id} nnot found ")

    changes = student.model_dump(exclude_unset=True)
    # changing the new value with old using for loop
    for key,value in changes.items():
        setattr(student_original,key,value)
    
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400,detail=f"email for {student.email} already exist ")

    db.refresh(student_original)
    return student_original
    
"""----------------------------------------------------------------------------------------------------------"""
#Delete the row in postgres

@app.delete("/DeleteStudent/{student_id}",tags=["DELETE ROUTE"])
def DeleteStudent(
    student_id : str = Path(...,description="the Id of the student") ,
    db  : Session = Depends(get_db)
 ):
    student = db.get(Student,student_id)
    if student is None:
        raise HTTPException(status_code=404,detail=f"Student ID : {student_id} Not Found")

    db.delete(student)
    db.commit()
    return f"Student ID : {student_id} is deleted successfully"

"""---------------------------------------------------------------------------------------------------------------------"""
from sqlalchemy import func
#Get all students (filters + Sort + Paginate)
SORT_FIELDS = ["marks","age","name"]
SORT_ORDERS = ["asc","desc"]

@app.get("/students",tags=["GET ROUTE"])
def get_all(
    course  : str | None = Query(None,description="Show only student in this course",examples=['Python']),
    sort_by : str | None = Query(None,description="Sort by marks,age or name"),
    order   : str = Query("asc",description="asc or desc", examples=["asc","desc"]),
    page    : int = Query(1,ge=1,description="Which page? (starting from 1)"),
    limit   : int = Query(2,ge=1,le=100,description="How many student in one page (1 to 100)"),
    db  : Session = Depends(get_db)
):
    if sort_by is None and sort_by not in SORT_FIELDS:
        raise HTTPException(status_code=400,detail=f"Invalid sort_by : {sort_by} ,Choose from {SORT_FIELDS}")
    if order is None and order not in SORT_ORDERS:
        raise HTTPException(status_code=400,detail=f"Invalid order : {order} , Choose from {SORT_ORDERS} ")

    query = db.query(Student) #SELECT * FROM students_records

    if course: #WHERE -> SLECT * FROM student_records WHERE course == "Python";
        query = query.filter(func.lower(Student.course) == course.lower())

    total_students = query.count()

    if sort_by:
        column = getattr(Student,sort_by)
        if order == "desc":
            query = query.order_by(column.desc())
        else:
            query = query.order_by(column.desc())
    else:
        query = query.order_by(Student.id)   #Fixed order, so pages never repeat a student

    start = (page-1)*limit
    student = query.offset(start).limit(limit).all()

    return{
        "page" : page,
        "limit" : limit,
        "total_students" : total_students,
        "students" : student
    }



    
    


    