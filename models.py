from sqlalchemy import Column, Integer, String, Date, Time, ForeignKey
from sqlalchemy.orm import relationship, declarative_base

Base = declarative_base()

class Department(Base):
    __tablename__ = 'Department'
    Dep_ID = Column(Integer, primary_key=True)
    Dep_Name = Column(String(100))
    groups = relationship("Groupp", back_populates="department")
    teachers = relationship("Teacher", back_populates="department")

class Groupp(Base):
    __tablename__ = 'Groupp'
    Group_ID = Column(Integer, primary_key=True)
    Group_Name = Column(String(10))
    Dep_ID = Column(Integer, ForeignKey('Department.Dep_ID'), nullable=False)
    department = relationship("Department", back_populates="groups")
    students = relationship("Student", back_populates="group")
    schedules = relationship("Schedule", back_populates="group")

class Student(Base):
    __tablename__ = 'Student'
    Student_ID = Column(Integer, primary_key=True)
    Student_Name = Column(String(30))
    Student_BD = Column(Date)
    Group_ID = Column(Integer, ForeignKey('Groupp.Group_ID'), nullable=False)
    group = relationship("Groupp", back_populates="students")
    grades = relationship("Grade", back_populates="student")
    gradebooks = relationship("Gradebook", back_populates="student")

class Teacher(Base):
    __tablename__ = 'Teacher'
    Teacher_ID = Column(Integer, primary_key=True)
    Teacher_Name = Column(String(30))
    Teacher_Exp = Column(Integer)
    Dep_ID = Column(Integer, ForeignKey('Department.Dep_ID'), nullable=False)
    department = relationship("Department", back_populates="teachers")
    grades = relationship("Grade", back_populates="teacher")
    gradebooks = relationship("Gradebook", back_populates="teacher")

class Subjectt(Base):
    __tablename__ = 'Subjectt'
    Subj_ID = Column(Integer, primary_key=True)
    Subj_Name = Column(String(20))
    grades = relationship("Grade", back_populates="subject")
    gradebooks = relationship("Gradebook", back_populates="subject")
    schedules = relationship("Schedule", back_populates="subject")

class Grade(Base):
    __tablename__ = 'Grade'
    Grade_ID = Column(Integer, primary_key=True)
    Grade_Number = Column(Integer)
    Grade_Date = Column(Date)
    Student_ID = Column(Integer, ForeignKey('Student.Student_ID'), nullable=False)
    Subj_ID = Column(Integer, ForeignKey('Subjectt.Subj_ID'), nullable=False)
    Teacher_ID = Column(Integer, ForeignKey('Teacher.Teacher_ID'), nullable=False)
    student = relationship("Student", back_populates="grades")
    subject = relationship("Subjectt", back_populates="grades")
    teacher = relationship("Teacher", back_populates="grades")

class Gradebook(Base):
    __tablename__ = 'Gradebook'
    Book_ID = Column(Integer, primary_key=True)
    Book_Grade = Column(Integer)
    Student_ID = Column(Integer, ForeignKey('Student.Student_ID'), nullable=False)
    Subj_ID = Column(Integer, ForeignKey('Subjectt.Subj_ID'), nullable=False)
    Teacher_ID = Column(Integer, ForeignKey('Teacher.Teacher_ID'), nullable=False)
    student = relationship("Student", back_populates="gradebooks")
    subject = relationship("Subjectt", back_populates="gradebooks")
    teacher = relationship("Teacher", back_populates="gradebooks")

class Subj_Type(Base):
    __tablename__ = 'Subj_Type'
    Typ_ID = Column(Integer, primary_key=True)
    Typ_Name = Column(String(50))
    schedules = relationship("Schedule", back_populates="subj_type")

class Schedule(Base):
    __tablename__ = 'Schedule'
    Sch_ID = Column(Integer, primary_key=True)
    Sch_Day = Column(Date)
    Sch_Time = Column(Time)
    Subj_ID = Column(Integer, ForeignKey('Subjectt.Subj_ID'), nullable=False)
    Group_ID = Column(Integer, ForeignKey('Groupp.Group_ID'), nullable=False)
    Typ_ID = Column(Integer, ForeignKey('Subj_Type.Typ_ID'), nullable=False)
    subject = relationship("Subjectt", back_populates="schedules")
    group = relationship("Groupp", back_populates="schedules")
    subj_type = relationship("Subj_Type", back_populates="schedules")

