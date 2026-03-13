import strawberry
from typing import List, Optional
from datetime import date, datetime
from sqlalchemy.orm import Session
from database import SessionLocal, engine
import models

# Create tables
models.Base.metadata.create_all(bind=engine)

@strawberry.type
class StudentType:
    id: int
    name: str
    email: str

@strawberry.type
class CourseType:
    id: int
    name: str
    semester: str

@strawberry.type
class AttendanceType:
    id: int
    student_id: int
    course_id: int
    date: date
    status: str

@strawberry.type
class ReportType:
    id: int
    student_id: int
    total_classes: int
    present_count: int
    absent_count: int
    attendance_percentage: float
    student: StudentType

@strawberry.input
class MarkAttendanceInput:
    studentId: int
    courseId: int
    status: str
    date: Optional[str] = None # YYYY-MM-DD

@strawberry.type
class Query:
    @strawberry.field
    def attendance(self, studentId: int, courseId: Optional[int] = None) -> List[AttendanceType]:
        db = SessionLocal()
        try:
            query = db.query(models.Attendance).filter(models.Attendance.student_id == studentId)
            if courseId:
                query = query.filter(models.Attendance.course_id == courseId)
            records = query.all()
            return [
                AttendanceType(
                    id=r.id,
                    student_id=r.student_id,
                    course_id=r.course_id,
                    date=r.date,
                    status=r.status
                ) for r in records
            ]
        finally:
            db.close()

    @strawberry.field
    def attendance_percentage(self, studentId: int) -> float:
        db = SessionLocal()
        try:
            total_classes = db.query(models.Attendance).filter(models.Attendance.student_id == studentId).count()
            if total_classes == 0:
                return 0.0
            present_count = db.query(models.Attendance).filter(
                models.Attendance.student_id == studentId,
                models.Attendance.status == "present"
            ).count()
            return (present_count / total_classes) * 100
        finally:
            db.close()

    @strawberry.field
    def reports(self) -> List[ReportType]:
        db = SessionLocal()
        try:
            students = db.query(models.Student).all()
            reports = []
            for student in students:
                total_classes = db.query(models.Attendance).filter(models.Attendance.student_id == student.id).count()
                present_count = db.query(models.Attendance).filter(
                    models.Attendance.student_id == student.id,
                    models.Attendance.status == "present"
                ).count()
                absent_count = db.query(models.Attendance).filter(
                    models.Attendance.student_id == student.id,
                    models.Attendance.status == "absent"
                ).count()
                
                if total_classes == 0:
                    percentage = 0.0
                else:
                    percentage = (present_count / total_classes) * 100
                
                # Update or create report in DB
                report_obj = db.query(models.Report).filter(models.Report.student_id == student.id).first()
                if report_obj:
                    report_obj.total_classes = total_classes
                    report_obj.present_count = present_count
                    report_obj.absent_count = absent_count
                    report_obj.attendance_percentage = percentage
                else:
                    report_obj = models.Report(
                        student_id=student.id,
                        total_classes=total_classes,
                        present_count=present_count,
                        absent_count=absent_count,
                        attendance_percentage=percentage
                    )
                    db.add(report_obj)
                db.commit()
                db.refresh(report_obj)

                reports.append(ReportType(
                    id=report_obj.id,
                    student_id=report_obj.student_id,
                    total_classes=report_obj.total_classes,
                    present_count=report_obj.present_count,
                    absent_count=report_obj.absent_count,
                    attendance_percentage=report_obj.attendance_percentage,
                    student=StudentType(id=student.id, name=student.name, email=student.email)
                ))
            return reports
        finally:
            db.close()

@strawberry.type
class Mutation:
    @strawberry.mutation
    def markAttendance(self, input: MarkAttendanceInput) -> AttendanceType:
        db = SessionLocal()
        try:
            # Date validation
            attendance_date = date.today()
            if input.date:
                try:
                    attendance_date = datetime.strptime(input.date, "%Y-%m-%d").date()
                except ValueError:
                    raise Exception("Invalid date format. Use YYYY-MM-DD")

            if attendance_date > date.today():
                raise Exception("cannot mark attendance for a future date")

            # Duplicate prevention
            existing = db.query(models.Attendance).filter(
                models.Attendance.student_id == input.studentId,
                models.Attendance.course_id == input.courseId,
                models.Attendance.date == attendance_date
            ).first()
            
            if existing:
                raise Exception(f"Attendance already marked for student {input.studentId} in course {input.courseId} on {attendance_date}")

            # Validate status
            if input.status not in ["present", "absent"]:
                raise Exception("Status must be 'present' or 'absent'")

            # Create record
            new_attendance = models.Attendance(
                student_id=input.studentId,
                course_id=input.courseId,
                date=attendance_date,
                status=input.status
            )
            db.add(new_attendance)
            db.commit()
            db.refresh(new_attendance)
            
            return AttendanceType(
                id=new_attendance.id,
                student_id=new_attendance.student_id,
                course_id=new_attendance.course_id,
                date=new_attendance.date,
                status=new_attendance.status
            )
        finally:
            db.close()

schema = strawberry.Schema(query=Query, mutation=Mutation)
