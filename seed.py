from database import SessionLocal, engine
import models

# Create tables
models.Base.metadata.create_all(bind=engine)

def seed():
    db = SessionLocal()
    try:
        # Check if already seeded
        if db.query(models.Student).first():
            print("Database already seeded.")
            return

        # Add Students
        s1 = models.Student(name="Alice Johnson", email="alice@example.com")
        s2 = models.Student(name="Bob Smith", email="bob@example.com")
        db.add_all([s1, s2])
        
        # Add Courses
        c1 = models.Course(name="Computer Science 101", semester="Fall 2025")
        c2 = models.Course(name="Mathematics 201", semester="Spring 2026")
        db.add_all([c1, c2])
        
        # Add Instructors
        i1 = models.Instructor(name="Dr. Brown", department="CS")
        i2 = models.Instructor(name="Prof. Green", department="Math")
        db.add_all([i1, i2])
        
        db.commit()
        print("Database seeded successfully.")
    except Exception as e:
        print(f"Error seeding database: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed()
