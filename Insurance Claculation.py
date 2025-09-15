from datetime import datetime
import psycopg2

# ------------------ Step 1: Calculate Age ------------------
def calculate_age(dob: str) -> int:
    """
    Calculate age in years from a DOB string (format: DD-MM-YYYY).
    """
    dob = datetime.strptime(dob, "%d-%m-%Y")
    today = datetime.today()
    age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
    return age


# ------------------ Step 2: Calculate Sum Insured ------------------
def get_insured_amount(age: int, loan_amount: int) -> int:
    """
    Returns insured amount based on age and loan amount using slab grid.
    """
    grid = {
        (18, 45): [
            (0, 2000000, "actual"),
            (2000001, 3000000, "actual"),
            (3000001, 4000000, "actual"),
            (4000001, 10000000, 4000000),
        ],
        (46, 50): [
            (0, 2000000, "actual"),
            (2000001, 3000000, "actual"),
            (3000001, 4000000, 3000000),
            (4000001, 10000000, "actual"),
        ],
        (51, 60): [
            (0, 2000000, "actual"),
            (2000001, 3000000, 2000000),
            (3000001, 4000000, 2000000),
            (4000001, 10000000, "actual"),
        ],
        (61, 65): [
            (0, 2000000, "actual"),
            (2000001, 3000000, 3000000),
            (3000001, 4000000, 3000000),
            (4000001, 10000000, "actual"),
        ],
    }

    if loan_amount <= 0 or loan_amount > 10000000:
        raise ValueError("❌ Please enter a valid Loan Amount (0 < amount ≤ 1 Crore)")

    if age < 18 or age > 65:
        raise ValueError("❌ Age should be between 18 and 65 years")

    for (age_min, age_max), rules in grid.items():
        if age_min <= age <= age_max:
            for min_amt, max_amt, insured_amt in rules:
                if min_amt <= loan_amount <= max_amt:
                    return loan_amount if insured_amt == "actual" else insured_amt

    raise ValueError("❌ No matching slab found for given age and loan amount")


# ------------------ Step 3: Fetch Premium Slab & Calculate Premium ------------------
def calculate_premium(age: int, tenure: int, sum_insured: int, conn):
    """
    Calculate insurance premium and GST based on DB slab.
    """
    cur = conn.cursor()
    query = """
        SELECT rate
        FROM darshan.insurance_data
        WHERE age = %s
          AND tenure = %s;
    """
    cur.execute(query, (age, tenure))
    row = cur.fetchone()
    cur.close()

    if not row:
        raise ValueError(f"❌ No premium slab found for age={age} and tenure={tenure}")

    rate = float(row[0])
    premium = (sum_insured/100000) * rate
    premium_with_gst = premium * 1.18  # 18% GST

    return round(premium, 2), round(premium_with_gst, 2)


# ------------------ Step 4: Main Flow ------------------
if __name__ == "__main__":
    # User Inputs
    loan_amount = int(input("Enter Loan Amount: "))
    tenure = int(input("Enter Tenure (in years): "))
    dob = input("Enter Date of Birth (DD-MM-YYYY): ")

    # Calculate Age
    age = calculate_age(dob)

    # Calculate Sum Insured
    sum_insured = get_insured_amount(age, loan_amount)

    # Connect to DB
    conn = psycopg2.connect(
        host="database-1.cr8kkoia8urp.ap-south-1.rds.amazonaws.com",
        database="darshan_db",
        user="postgres",
        password="J5zx*gW95z&="
    )

    # Calculate Premium
    premium, premium_with_gst = calculate_premium(age, tenure, sum_insured, conn)

    conn.close()

    # Output
    print("\n---- Insurance Calculation ----")
    print(f"Loan Amount      : {loan_amount}")
    print(f"Tenure (years)   : {tenure}")
    print(f"Age              : {age}")
    print(f"Sum Insured      : {sum_insured}")
    print(f"Premium          : {premium}")
    print(f"Premium + GST    : {premium_with_gst}")
