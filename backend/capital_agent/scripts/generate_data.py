import json
import random
import uuid
from faker import Faker
from datetime import date, datetime, timedelta
import os
from pathlib import Path

random.seed(42)
fake = Faker()
fake.seed_instance(42)

# Define financial products with subtypes and descriptions
financial_products = {
    "checking account": {
        "basic": "A simple checking account for everyday banking needs.",
        "premium": "A premium account with added benefits and lower fees.",
        "student": "A checking account designed for students with no monthly fees.",
        "joint": "An account shared between two or more individuals."
    },
    "savings account": {
        "high-yield": "A savings account offering higher interest rates.",
        "regular": "Standard savings account with basic interest.",
        "fixed-term": "Savings account with fixed term and interest rate.",
        "tax-free": "Savings account with tax-free interest earnings."
    },
    "credit card": {
        "standard": "Basic credit card with standard interest rates.",
        "rewards": "Credit card offering rewards for purchases.",
        "secured": "Credit card backed by a cash deposit.",
        "business": "Credit card tailored for business expenses."
    },
    "mortgage": {
        "fixed-rate": "Mortgage with a fixed interest rate over the term.",
        "variable-rate": "Mortgage with interest rate that changes over time.",
        "interest-only": "Mortgage where only interest is paid initially.",
        "FHA": "Government-backed mortgage with lower down payments."
    },
    "life insurance": {
        "term": "Life insurance for a specific period.",
        "whole": "Permanent life insurance with fixed premiums.",
        "universal": "Flexible life insurance with investment options.",
        "variable": "Life insurance with variable investment components."
    },
    "investment fund": {
        "mutual": "Fund pooling money from many investors to buy securities.",
        "index": "Fund tracking a specific market index.",
        "hedge": "Fund using advanced strategies for high returns.",
        "ETF": "Exchange-traded fund traded like a stock."
    }
}

# Helper function to generate life events
def generate_life_events():
    possible_events = [
        "started a new business",
        "got married",
        "had a child recently",
        "bought a house",
        "retired",
        "moved to a new city",
        "changed career",
        "graduated from university"
    ]
    return random.sample(possible_events, k=random.randint(0, 2))


# Fraud alerts
def generate_fraud_alerts():
    alert_templates = [
        {
            "type": "AML",
            "severity": "high",
            "message": "High fraud risk detected. Review account activity."
        },
        {
            "type": "KYC",
            "severity": "medium",
            "message": "Customer identity verification pending."
        },
        {
            "type": "transaction",
            "severity": "low",
            "message": "Unusual transaction pattern observed."
        },
        {
            "type": "login",
            "severity": "medium",
            "message": "Multiple failed login attempts detected."
        }
    ]

    alerts = []
    for template in random.sample(alert_templates, k=random.randint(0, 1)):
        alert_date = fake.date_between(start_date='-2y', end_date='today')
        resolved = (datetime.now().date() - alert_date).days > 7

        alerts.append({
            **template,
            "alert_date": alert_date.isoformat(),
            "resolved": resolved
        })

    return alerts

# Determine overall risk profile based on alerts
def determine_risk_profile(alerts):
    severities = [alert['severity'] for alert in alerts]
    if 'high' in severities:
        return 'high'
    elif 'medium' in severities:
        return 'medium'
    else:
        return 'low'

# Recent searches generator
def generate_recent_searches():
    return random.sample([
        "Bank transfer", "Account statement", "Loan application",
        "Available insurance", "Transaction history", "Update personal information"
    ], k=random.randint(1, 4))


# Helper function to generate detailed product info
def generate_product_details():
    products = []
    selected_types = random.sample(list(financial_products.keys()), k=random.randint(1, 4))
    for product_type in selected_types:
        subtype = random.choice(list(financial_products[product_type].keys()))

        status = random.choice(["active", "inactive", "closed"])
        
        if status == "active": #significative balance
            balance = round(random.uniform(1000, 100000), 2)
        elif status == "inactive": #low balance
            balance = round(random.uniform(0, 5000), 2)
        else:  # closed
            balance = 0.0

        products.append({
            "product_name": f"{product_type}_{subtype}",
            "product_id": str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{product_type}_{subtype}")),
            "opened_date": fake.date_between(start_date='-5y', end_date='today').isoformat(),
            "status": status,
            "balance": balance, 
            "currency": "USD"
        })
    return products

# Loan generator
def generate_loans():
    loans = []
    for _ in range(random.randint(0, 2)):
        amount = round(random.uniform(1000, 50000), 2)
        status = random.choice(["active", "closed", "pending", "denied"])
        
        if status == "active":
            balance = round(random.uniform(0.1 * amount, amount), 2)  #still paying
        elif status == "closed":
            balance = 0.0  # already paid
        elif status == "pending":
            balance = amount  # not approved yet
        else:  # denied
            balance = 0.0 

        loan_date = fake.date_between(start_date='-5y', end_date='now').isoformat(),
        loan_key = f"{loan_date}_{amount}_{balance}_{status}"
        loan_application_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, loan_key))

        loans.append({
            "loan_application_id": loan_application_id,
            "loan_date": loan_date,
            "amount": amount,
            "balance": balance,
            "status": status,
            "interest_rate": round(random.uniform(1.0, 15.0), 2),
            "currency": "USD"
        })
    return loans

# Customer generator
def generate_customer():
    alerts = generate_fraud_alerts()
    
    birth_date = fake.date_of_birth(minimum_age=18, maximum_age=75)
    today = date.today()
    age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))

    full_name = fake.name()
    first_name = full_name.split()[0]
    gender = "female" if first_name[-1].lower() in ['a', 'e'] else "male"

    customer_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, full_name))


    accounts = []
    products = generate_product_details()
    checking_count = products.count("checking account")
    savings_count = products.count("savings account")

    for _ in range(checking_count):
        accounts.append(fake.iban())

    for _ in range(savings_count):
        accounts.append(fake.iban())

    if not accounts:
        accounts.append(fake.iban())

    return {
        "customer_id": customer_id,
        "personal": {
            "full_name": full_name,
            "dob": birth_date.isoformat(),
            "age": age,
            "gender": gender,
            "contact": {
                "email": fake.email(),
                "phone": fake.phone_number()
                },
        },
        "addresses": {
            "type": "billing",
            "street": fake.street_address(),
            "city": fake.city(),
            "state": fake.state(),
            "zip": fake.zipcode(),
            "country": fake.country()
        },
        "crm": {
            "segment": random.choice(["premium", "standard", "basic"]),
            "contact_preference": random.choice(["email", "phone", "sms"]),
            "last_interaction": fake.date_between(start_date='-6mo', end_date='today').isoformat(),
            "preferred_language": random.choice(["es", "en", "fr", "de", "it"]),
            "app_usage_frequency": random.choice(["high", "medium", "low"])
        },
        "financials": {  
            "income": random.randint(20, 150) * 1000,
            "credit_score": random.randint(300, 850),
            "accounts": accounts,
            "products": products,
            "life_events": generate_life_events()
        },
        "loans": generate_loans(),
        "fraud": {
            "alerts": alerts,
            "overall_risk_profile": determine_risk_profile(alerts)
        },
        "digital_activity": {
            "last_login": fake.date_between(start_date='-30d', end_date='now').isoformat(),
            "devices": random.sample(["iOS", "Android", "Windows", "MacOS", "Linux"], k=random.randint(1, 3)),
            "app_sessions": random.randint(1, 100),
            "recent_searches": generate_recent_searches()
        }
    }

PROJECT_ROOT = Path(__file__).resolve().parent.parent 
DATA_DIR = PROJECT_ROOT / "data"
CATALOG_DIR = DATA_DIR / "products"
CUSTOMERS_DIR = DATA_DIR / "customers"

# Create needed folders
for d in (CATALOG_DIR, CUSTOMERS_DIR):
    d.mkdir(parents=True, exist_ok=True)

output_dir_products = str(CATALOG_DIR)
os.makedirs(output_dir_products, exist_ok=True)

# Function to generate and save each product type with all its subtypes in one JSON file
def generate_catalog():
    for product_type, subtypes in financial_products.items():
        product_dict = {}
        for subtype, description in subtypes.items():
            prod_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{product_type}_{subtype}"))
            prod_id_info = {
                "id": prod_id,
                "type": product_type,
                "subtype": subtype,
                "description": description
            }
            product_dict[f'{product_type}_{subtype}'] = prod_id_info

        filename = os.path.join(output_dir_products, f"{product_type.replace(' ', '_')}.json")
        with open(filename, "w") as f:
            json.dump(product_dict, f, indent=2)

# Generate and save the catalog
generate_catalog()

print("JSON files created: one per product type, each containing all its subtypes.")


print("Individual JSON files for each product subtype have been created.")

customers_amount = 50
output_dir_customers = str(CUSTOMERS_DIR)
os.makedirs(output_dir_customers, exist_ok=True)

for _ in range(customers_amount):
    customer = generate_customer()
    customer_id = customer["customer_id"]
    filename = os.path.join(output_dir_customers, f"customer_{customer_id}.json")
    with open(filename, "w") as f:
        json.dump(customer, f, indent=2)


print(f"{customers_amount} customer JSON files created.")