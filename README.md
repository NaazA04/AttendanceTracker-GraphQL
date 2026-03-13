# Class Attendance Tracker API

A robust GraphQL API built with FastAPI and Strawberry for tracking student attendance, managing courses, and generating attendance reports.

## 🚀 Tech Stack

- **Framework:** [FastAPI](https://fastapi.tiangolo.com/)
- **GraphQL:** [Strawberry GraphQL](https://strawberry.rocks/)
- **ORM:** [SQLAlchemy](https://www.sqlalchemy.org/)
- **Database:** SQLite
- **Language:** Python 3.x

## ✨ Key Features

- **Attendance Management:** Mark students as present or absent for specific courses.
- **Report Generation:** Automatically calculate attendance percentages and track total classes, present counts, and absent counts.
- **Date Validation:** Prevents marking attendance for future dates.
- **Duplicate Prevention:** Ensures attendance is only marked once per student, per course, per day.
- **Data Seeding:** Includes a script to quickly populate the database with sample data.

## 📂 Project Structure

- `main.py`: Entry point for the FastAPI application.
- `schema.py`: GraphQL schema definitions (Queries, Mutations, and Types).
- `models.py`: SQLAlchemy database models.
- `database.py`: Database configuration and session management.
- `seed.py`: Script for seeding the database with initial data.
- `verify.py`: Utility for verifying database contents.

## 🛠️ Setup and Installation

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd Attendance-tracker
   ```

2. **Install dependencies:**
   ```bash
   pip install fastapi strawberry-graphql[fastapi] sqlalchemy uvicorn
   ```

3. **Seed the database (Optional):**
   ```bash
   python seed.py
   ```

4. **Run the application:**
   ```bash
   python main.py
   ```

## 📖 Usage

Once the server is running, access the GraphQL playground at:
`http://localhost:8000/graphql`

### Example Queries

#### Get Attendance Records
```graphql
query {
  attendance(studentId: 1) {
    id
    date
    status
    courseId
  }
}
```

#### Get Attendance Reports
```graphql
query {
  reports {
    student {
      name
      email
    }
    totalClasses
    presentCount
    attendancePercentage
  }
}
```

### Example Mutations

#### Mark Attendance
```graphql
mutation {
  markAttendance(input: {
    studentId: 1,
    courseId: 1,
    status: "present",
    date: "2026-03-13"
  }) {
    id
    status
    date
  }
}
```
