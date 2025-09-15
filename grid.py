from datetime import datetime
import sys

loan_amount = int(input("Enter Loan Amount: "))

# 🚨 Loan Amount Validation
if loan_amount <= 0 or loan_amount > 10_000_000:
    print("❌ Please enter a valid Loan Amount (must be between 1 and 10,000,000).")
    sys.exit()

tenure = int(input("Enter Tenure (in months): "))
dob = input("Enter Date of Birth (DD-MM-YYYY): ")

def calculate_age(dob: str) -> int:
    """
    Calculate age in years from a DOB string (format: DD-MM-YYYY).
    """
    dob = datetime.strptime(dob, "%d-%m-%Y")
    today = datetime.today()
    age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
    return age

def get_insured_amount(age: int, loan_amount: int) -> int:
    """
    Returns insured amount based on age and loan amount.
    If loan_amount is less than the max slab cap, use actual loan_amount.
    """
    grid = {
        (18, 45): [
            (0, 2000000, 2000000),
            (2000001, 3000000, 3000000),
            (3000001, 4000000, 4000000),
            (4000001, 10000000, 4000000),
        ],
        (46, 50): [
            (0, 2000000, 2000000),
            (2000001, 3000000, 3000000),
            (3000001, 4000000, 3000000),
            (4000001, 10000000, 3000000),
        ],
        (51, 60): [
            (0, 2000000, 2000000),
            (2000001, 3000000, 2000000),
            (3000001, 4000000, 2000000),
            (4000001, 10000000, 2000000),
        ],
        (61, 65): [
            (0, 2000000, 2000000),
            (2000001, 3000000, 3000000),
            (3000001, 4000000, 3000000),
            (4000001, 10000000, 10000000),
        ],
    }

    for (age_min, age_max), rules in grid.items():
        if age_min <= age <= age_max:
            for min_amt, max_amt, insured_amt in rules:
                if min_amt <= loan_amount <= max_amt:
                    return min(loan_amount, insured_amt)

    raise ValueError("No matching slab found for given age and loan amount")

# ✅ Calculate Age
age = calculate_age(dob)

# 🚨 Age Validation
if age < 18 or age > 65:
    print("Age Should be between 18 to 65")
    sys.exit()

# ✅ Get Insured Amount
sum_insured_amount = get_insured_amount(age, loan_amount)

print(f"\nLoan Amount: {loan_amount}")
print(f"Tenure: {tenure} months")
print(f"Age: {age}")
print(f"Sum Insured Amount: {sum_insured_amount}")