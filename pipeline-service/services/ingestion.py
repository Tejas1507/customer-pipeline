import httpx
from datetime import datetime, date
from decimal import Decimal
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert as pg_insert
from models.customer import Customer

FLASK_BASE_URL = "http://mock-server:5000"
PAGE_LIMIT = 10

def parse_date(value: str | None) -> date | None:
    if not value:
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        return None

def parse_datetime(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    
def fetch_all_customers() -> list[dict]:
    all_customers = []
    page = 1

    with httpx.Client(timeout=30.0) as client:
        while True:
            response = client.get(
                f"{FLASK_BASE_URL}/api/customers",
                params={"page": page, "limit": PAGE_LIMIT}
            )
            response.raise_for_status()
            payload = response.json()

            data  = payload.get("data", [])
            total = payload.get("total", 0)

            all_customers.extend(data)

            if len(all_customers) >= total or len(data) == 0:
                break
            page += 1

    return all_customers

def upsert_customers(customers: list[dict], db: Session) -> int:
    if not customers:
        return 0
    rows = []
    for customer in customers:
        rows.append(
            {
            "customer_id":     customer.get("customer_id"),
            "first_name":      customer.get("first_name"),
            "last_name":       customer.get("last_name"),
            "email":           customer.get("email"),
            "phone":           customer.get("phone"),
            "address":         customer.get("address"),
            "date_of_birth":   parse_date(customer.get("date_of_birth")),
            "account_balance": Decimal(str(customer["account_balance"])) if customer.get("account_balance") is not None else None,
            "created_at":      parse_datetime(customer.get("created_at")),
            }
        )

    stmt = pg_insert(Customer).values(rows)
    stmt = stmt.on_conflict_do_update(
        index_elements=["customer_id"],
        set_={
            "first_name":      stmt.excluded.first_name,
            "last_name":       stmt.excluded.last_name,
            "email":           stmt.excluded.email,
            "phone":           stmt.excluded.phone,
            "address":         stmt.excluded.address,
            "date_of_birth":   stmt.excluded.date_of_birth,
            "account_balance": stmt.excluded.account_balance,
            "created_at":      stmt.excluded.created_at,
        }
    )
    
    db.execute(stmt)
    db.commit()

    return len(rows)

def run_ingestion(db: Session) -> dict:
    customers = fetch_all_customers()
    count = upsert_customers(customers, db)
    return {"status": "success", "records_processed": count}