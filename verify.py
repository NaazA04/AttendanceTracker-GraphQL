import httpx
import json
import time
import subprocess
import os

# Start the server in the background
server_process = subprocess.Popen(["python3", "main.py"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
time.sleep(2) # Wait for server to start

URL = "http://localhost:8000/graphql"

def run_query(query, variables=None):
    response = httpx.post(URL, json={"query": query, "variables": variables})
    return response.json()

try:
    print("--- Starting Verification ---")

    # 1. Attendance marking
    print("\n1. Testing Attendance Marking...")
    mutation = """
    mutation {
      markAttendance(input: { studentId: 1, courseId: 1, status: "present", date: "2026-03-12" }) {
        id
        status
        date
      }
    }
    """
    res = run_query(mutation)
    print(json.dumps(res, indent=2))
    assert "data" in res and res["data"]["markAttendance"]["status"] == "present"

    # 2. Duplicate prevention
    print("\n2. Testing Duplicate Prevention...")
    res = run_query(mutation)
    print(json.dumps(res, indent=2))
    assert "errors" in res and "already marked" in res["errors"][0]["message"]

    # 3. Date validation
    print("\n3. Testing Date Validation...")
    invalid_mutation = """
    mutation {
      markAttendance(input: { studentId: 1, courseId: 1, status: "present", date: "invalid-date" }) {
        id
      }
    }
    """
    res = run_query(invalid_mutation)
    print(json.dumps(res, indent=2))
    assert "errors" in res and "Invalid date format" in res["errors"][0]["message"]

    # 4. Course filtering
    print("\n4. Testing Course Filtering...")
    # Mark another attendance for a different course
    run_query("""
    mutation {
      markAttendance(input: { studentId: 1, courseId: 2, status: "absent", date: "2026-03-12" }) {
        id
      }
    }
    """)
    query = """
    query {
      attendance(studentId: 1, courseId: 1) {
        date
        status
      }
    }
    """
    res = run_query(query)
    print(json.dumps(res, indent=2))
    assert len(res["data"]["attendance"]) == 1

    # 5. Report generation & Percentage calculation
    print("\n5. Testing Report Generation & Percentage Calculation...")
    # Student 1 has 1 present (course 1) and 1 absent (course 2) -> 50%
    query_reports = """
    query {
      reports {
        student {
          name
        }
        attendancePercentage
      }
    }
    """
    res = run_query(query_reports)
    print(json.dumps(res, indent=2))
    found_alice = False
    for r in res["data"]["reports"]:
        if r["student"]["name"] == "Alice Johnson":
            assert r["attendancePercentage"] == 50.0
            found_alice = True
    assert found_alice

    print("\n--- All Tests Passed! ---")

finally:
    server_process.terminate()
