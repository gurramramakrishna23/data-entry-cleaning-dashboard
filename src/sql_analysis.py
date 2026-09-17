
from sqlalchemy import create_engine, text


# =========================================================
# DATABASE CONNECTION
# =========================================================

database_file = "data/employee_database.db"

engine = create_engine(
    f"sqlite:///{database_file}"
)


# =========================================================
# HELPER FUNCTION
# =========================================================

def execute_query(query):
    """
    Execute a SQL query and return the results.
    """

    with engine.connect() as connection:

        result = connection.execute(
            text(query)
        )

        return result.fetchall()


# =========================================================
# 1. TOTAL EMPLOYEES
# =========================================================

print("\n" + "=" * 60)
print("1. TOTAL EMPLOYEES")
print("=" * 60)

query = """
SELECT
    COUNT(*) AS total_employees
FROM employees;
"""

rows = execute_query(query)

for row in rows:

    print(
        "Total Employees:",
        row.total_employees
    )


# =========================================================
# 2. ACTIVE EMPLOYEES
# =========================================================

print("\n" + "=" * 60)
print("2. ACTIVE EMPLOYEES")
print("=" * 60)

query = """
SELECT
    COUNT(*) AS active_employees
FROM employees
WHERE Status = 'Active';
"""

rows = execute_query(query)

for row in rows:

    print(
        "Active Employees:",
        row.active_employees
    )


# =========================================================
# 3. EMPLOYEES BY DEPARTMENT
# =========================================================

print("\n" + "=" * 60)
print("3. EMPLOYEES BY DEPARTMENT")
print("=" * 60)

query = """
SELECT
    Department,
    COUNT(*) AS employee_count
FROM employees
GROUP BY Department
ORDER BY employee_count DESC;
"""

rows = execute_query(query)

for row in rows:

    print(
        row.Department,
        "→",
        row.employee_count
    )


# =========================================================
# 4. AVERAGE SALARY
# =========================================================

print("\n" + "=" * 60)
print("4. AVERAGE SALARY")
print("=" * 60)

query = """
SELECT
    AVG(Salary) AS average_salary
FROM employees;
"""

rows = execute_query(query)

for row in rows:

    print(
        "Average Salary: ₹{:,.2f}".format(
            row.average_salary
        )
    )


# =========================================================
# 5. AVERAGE SALARY BY DEPARTMENT
# =========================================================

print("\n" + "=" * 60)
print("5. AVERAGE SALARY BY DEPARTMENT")
print("=" * 60)

query = """
SELECT
    Department,
    ROUND(AVG(Salary), 2) AS average_salary
FROM employees
GROUP BY Department
ORDER BY average_salary DESC;
"""

rows = execute_query(query)

for row in rows:

    print(
        row.Department,
        "→ ₹",
        row.average_salary
    )


# =========================================================
# 6. HIGHEST PAID EMPLOYEES
# =========================================================

print("\n" + "=" * 60)
print("6. TOP 5 HIGHEST PAID EMPLOYEES")
print("=" * 60)

query = """
SELECT
    Employee_ID,
    Name,
    Department,
    Salary
FROM employees
ORDER BY Salary DESC
LIMIT 5;
"""

rows = execute_query(query)

for row in rows:

    print(
        row.Employee_ID,
        "|",
        row.Name,
        "|",
        row.Department,
        "| ₹",
        row.Salary
    )


# =========================================================
# 7. EMPLOYEES BY CITY
# =========================================================

print("\n" + "=" * 60)
print("7. EMPLOYEES BY CITY")
print("=" * 60)

query = """
SELECT
    City,
    COUNT(*) AS employee_count
FROM employees
GROUP BY City
ORDER BY employee_count DESC;
"""

rows = execute_query(query)

for row in rows:

    print(
        row.City,
        "→",
        row.employee_count
    )


# =========================================================
# 8. ACTIVE EMPLOYEES BY DEPARTMENT
# =========================================================

print("\n" + "=" * 60)
print("8. ACTIVE EMPLOYEES BY DEPARTMENT")
print("=" * 60)

query = """
SELECT
    Department,
    COUNT(*) AS active_employees
FROM employees
WHERE Status = 'Active'
GROUP BY Department
ORDER BY active_employees DESC;
"""

rows = execute_query(query)

for row in rows:

    print(
        row.Department,
        "→",
        row.active_employees
    )


# =========================================================
# 9. SALARY RANGE
# =========================================================

print("\n" + "=" * 60)
print("9. SALARY RANGE")
print("=" * 60)

query = """
SELECT

    MIN(Salary) AS minimum_salary,

    MAX(Salary) AS maximum_salary,

    MAX(Salary) - MIN(Salary) AS salary_range

FROM employees;
"""

rows = execute_query(query)

for row in rows:

    print(
        "Minimum Salary: ₹{:,.2f}".format(
            row.minimum_salary
        )
    )

    print(
        "Maximum Salary: ₹{:,.2f}".format(
            row.maximum_salary
        )
    )

    print(
        "Salary Range: ₹{:,.2f}".format(
            row.salary_range
        )
    )


# =========================================================
# 10. EMPLOYEES ABOVE AVERAGE SALARY
# =========================================================

print("\n" + "=" * 60)
print("10. EMPLOYEES ABOVE AVERAGE SALARY")
print("=" * 60)

query = """
SELECT
    Employee_ID,
    Name,
    Department,
    Salary
FROM employees
WHERE Salary > (
    SELECT AVG(Salary)
    FROM employees
)
ORDER BY Salary DESC;
"""

rows = execute_query(query)

for row in rows:

    print(
        row.Employee_ID,
        "|",
        row.Name,
        "|",
        row.Department,
        "| ₹",
        row.Salary
    )


# =========================================================
# 11. INVALID EMAILS
# =========================================================

print("\n" + "=" * 60)
print("11. INVALID EMAILS")
print("=" * 60)

query = """
SELECT
    Employee_ID,
    Name,
    Email
FROM employees
WHERE Email_Valid = 0;
"""

rows = execute_query(query)

if rows:

    for row in rows:

        print(
            row.Employee_ID,
            "|",
            row.Name,
            "|",
            row.Email
        )

else:

    print("No invalid emails found.")


# =========================================================
# 12. MISSING PHONE NUMBERS
# =========================================================

print("\n" + "=" * 60)
print("12. MISSING PHONE NUMBERS")
print("=" * 60)

query = """
SELECT
    Employee_ID,
    Name,
    Phone
FROM employees
WHERE Phone IS NULL;
"""

rows = execute_query(query)

if rows:

    for row in rows:

        print(
            row.Employee_ID,
            "|",
            row.Name,
            "| Phone: Missing"
        )

else:

    print("No missing phone numbers.")


# =========================================================
# COMPLETION
# =========================================================

print("\n" + "=" * 60)
print("SQL ANALYSIS COMPLETED")
print("=" * 60)