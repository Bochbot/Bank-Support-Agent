"""Database seeding script with realistic sample queries.

Creates 18 sample queries covering all banking document topics:
- Account opening (savings, checking)
- Loans and mortgages
- Fees (wire transfer, ATM, maintenance)
- Credit cards
- Branches
- Online banking and mobile app
- Wire transfers
- Investments

Includes realistic confidence distribution (70-98%) with 2-3 low-confidence queries
for testing the low-confidence endpoint.

Timing distribution matches Phase 2 actual performance:
- Agent 1 (Reformulation): 500-1500ms
- Agent 2 (Search): 4000-8000ms
- Agent 3 (Validation): 3000-6000ms
- Total: sum of agent timings

Sample queries spread across last 7 days for realistic dashboard visualization.
"""

import random
from datetime import datetime, timedelta

from sqlmodel import Session, select

from src.api.database import engine
from src.api.models import QueryLog


def seed_sample_queries():
    """Seed database with sample queries if empty.

    Idempotent: checks if data exists before seeding.
    Creates 18 sample queries with realistic data for dashboard demo.
    """
    with Session(engine) as session:
        # Check if database already has data
        existing = session.exec(select(QueryLog)).first()
        if existing:
            print("Database already contains queries. Skipping seeding.")
            return

        print("Database is empty. Seeding sample queries...")

        # Sample queries with realistic banking topics
        sample_queries = [
            # Account opening
            {
                "question": "What documents do I need to open a savings account?",
                "reformulated_query": "required documents savings account opening",
                "answer": "To open a savings account, you'll need a government-issued ID (driver's license or passport), proof of address (utility bill or bank statement), and Social Security number. You can complete the process online or at any branch location.",
                "confidence": 0.92,
                "source_document": "account_opening.pdf",
            },
            {
                "question": "What is the minimum balance for checking accounts?",
                "reformulated_query": "minimum balance requirement checking account",
                "answer": "Our Core Checking account requires a minimum daily balance of $500 to avoid the monthly maintenance fee. If your balance falls below this amount, a $12 monthly fee will apply.",
                "confidence": 0.95,
                "source_document": "core_checking.pdf",
            },
            # Loans and mortgages
            {
                "question": "What are the mortgage requirements?",
                "reformulated_query": "mortgage loan requirements eligibility",
                "answer": "To qualify for a mortgage, you'll need a minimum credit score of 620, a debt-to-income ratio below 43%, and a down payment of at least 3-20% depending on the loan type. We also require proof of employment and income verification.",
                "confidence": 0.88,
                "source_document": "loans_mortgages.pdf",
            },
            {
                "question": "How do I apply for a personal loan?",
                "reformulated_query": "personal loan application process",
                "answer": "You can apply for a personal loan online, by phone, or at any branch. The application takes about 10 minutes and requires your income information, employment details, and Social Security number. Loan decisions are typically made within 24-48 hours.",
                "confidence": 0.85,
                "source_document": "loans_mortgages.pdf",
            },
            # Fees
            {
                "question": "What are wire transfer fees?",
                "reformulated_query": "wire transfer fees domestic international",
                "answer": "Domestic wire transfers cost $25 for outgoing and $15 for incoming. International wire transfers are $45 for outgoing and $20 for incoming. Fees may be higher for same-day processing.",
                "confidence": 0.93,
                "source_document": "wire_transfers.pdf",
            },
            {
                "question": "What is the monthly maintenance fee?",
                "reformulated_query": "monthly account maintenance fee amount",
                "answer": "The monthly maintenance fee varies by account type. Core Checking has a $12 monthly fee (waived with $500 minimum balance), while Premium Checking has a $25 monthly fee (waived with $5,000 minimum balance or direct deposit).",
                "confidence": 0.91,
                "source_document": "fee_schedule.pdf",
            },
            {
                "question": "Are there ATM fees?",
                "reformulated_query": "ATM withdrawal fees out of network",
                "answer": "Using Bank of America ATMs is free for all account holders. Out-of-network ATM usage incurs a $2.50 fee per transaction. However, this fee is waived if you maintain a Premium Checking account.",
                "confidence": 0.94,
                "source_document": "fee_schedule.pdf",
            },
            # Credit cards
            {
                "question": "What credit cards do you offer?",
                "reformulated_query": "available credit card products types",
                "answer": "We offer several credit cards including Cash Rewards (1-3% cash back), Travel Rewards (unlimited 1.5 points per dollar), Premium Rewards (2-3 points per dollar on travel/dining), and Secured Credit Card for building credit. Each has different annual fees and rewards structures.",
                "confidence": 0.89,
                "source_document": "credit_cards.pdf",
            },
            {
                "question": "What is the annual fee for credit cards?",
                "reformulated_query": "credit card annual fee cost",
                "answer": "Annual fees vary by card: Cash Rewards and Travel Rewards have no annual fee, Premium Rewards has a $95 annual fee, and the Secured Credit Card has no annual fee. Premium benefits like travel insurance and airport lounge access are included with premium cards.",
                "confidence": 0.90,
                "source_document": "credit_cards.pdf",
            },
            # Branches
            {
                "question": "Where is the nearest branch?",
                "reformulated_query": "branch location finder near me",
                "answer": "To find the nearest branch, visit our website and use the Branch Locator tool, or call our customer service at 1-800-432-1000. Most major cities have multiple branch locations with extended hours.",
                "confidence": 0.87,
                "source_document": "branch_info.pdf",
            },
            {
                "question": "What are branch hours?",
                "reformulated_query": "branch operating hours weekday weekend",
                "answer": "Most branches are open Monday-Friday 9:00 AM - 5:00 PM, with extended hours until 6:00 PM on Fridays. Saturday hours are typically 9:00 AM - 1:00 PM. Hours may vary by location, so check with your local branch.",
                "confidence": 0.92,
                "source_document": "branch_info.pdf",
            },
            # Online banking and mobile app
            {
                "question": "How do I reset my online banking password?",
                "reformulated_query": "reset online banking password forgot",
                "answer": "Click 'Forgot Password' on the login page, enter your Online ID, and follow the verification steps. You'll receive a verification code via email or text. After verification, you can create a new password that meets our security requirements.",
                "confidence": 0.96,
                "source_document": "account_opening.pdf",
            },
            {
                "question": "Can I deposit checks with the mobile app?",
                "reformulated_query": "mobile check deposit app feature",
                "answer": "Yes, you can deposit checks using our mobile app. Simply open the app, select 'Deposit,' take photos of the front and back of your endorsed check, and submit. Deposits are typically available within 1-2 business days.",
                "confidence": 0.94,
                "source_document": "account_opening.pdf",
            },
            # Wire transfers
            {
                "question": "How long do international wire transfers take?",
                "reformulated_query": "international wire transfer processing time",
                "answer": "International wire transfers typically take 1-5 business days depending on the destination country and intermediary banks involved. Same-day processing is available for an additional fee if initiated before 2:00 PM EST.",
                "confidence": 0.88,
                "source_document": "wire_transfers.pdf",
            },
            {
                "question": "What information is needed for a wire transfer?",
                "reformulated_query": "wire transfer required information recipient",
                "answer": "You'll need the recipient's full name, bank name and address, account number, and routing number (for domestic) or SWIFT/BIC code (for international). For international transfers, you may also need the recipient's IBAN and intermediary bank information.",
                "confidence": 0.91,
                "source_document": "wire_transfers.pdf",
            },
            # Investments
            {
                "question": "What investment accounts are available?",
                "reformulated_query": "investment account types available options",
                "answer": "We offer Traditional IRAs, Roth IRAs, SEP IRAs for self-employed individuals, individual brokerage accounts, and custodial accounts for minors. Each account type has different tax advantages and contribution limits.",
                "confidence": 0.86,
                "source_document": "savings_investments.pdf",
            },
            {
                "question": "What are the fees for investment accounts?",
                "reformulated_query": "investment account fees management charges",
                "answer": "Self-directed investment accounts have no account maintenance fees, but trades cost $0 for online stock and ETF trades. Mutual fund trades may have transaction fees. Managed portfolio accounts have advisory fees ranging from 0.45% to 0.85% annually based on account size.",
                "confidence": 0.83,
                "source_document": "savings_investments.pdf",
            },
            # Low-confidence queries for testing
            {
                "question": "Can I get a loan without credit check?",
                "reformulated_query": "loan no credit check approval",
                "answer": "I don't have specific information about no-credit-check loans in our knowledge base. Most traditional loans require a credit check as part of the approval process. Please contact our loan department at 1-800-432-1000 for information about alternative loan options.",
                "confidence": 0.42,
                "source_document": "loans_mortgages.pdf",
            },
            {
                "question": "What cryptocurrency services do you offer?",
                "reformulated_query": "cryptocurrency trading services bitcoin",
                "answer": "I don't see information about cryptocurrency services in our current documentation. Bank of America's cryptocurrency policies may have evolved. Please check our website or contact customer service for the most up-to-date information on digital asset services.",
                "confidence": 0.38,
                "source_document": "savings_investments.pdf",
            },
        ]

        # Create QueryLog objects with realistic timing
        query_logs = []
        now = datetime.utcnow()

        for i, sample in enumerate(sample_queries):
            # Realistic agent timing distributions (Phase 2 actual performance)
            agent_1_ms = random.randint(500, 1500)
            agent_2_ms = random.randint(4000, 8000)
            agent_3_ms = random.randint(3000, 6000)
            total_ms = agent_1_ms + agent_2_ms + agent_3_ms

            # Spread timestamps across last 7 days
            days_ago = random.randint(0, 7)
            hours_ago = random.randint(0, 23)
            timestamp = now - timedelta(days=days_ago, hours=hours_ago)

            query_log = QueryLog(
                question=sample["question"],
                reformulated_query=sample["reformulated_query"],
                answer=sample["answer"],
                confidence=sample["confidence"],
                source_document=sample["source_document"],
                timestamp=timestamp,
                agent_1_ms=agent_1_ms,
                agent_2_ms=agent_2_ms,
                agent_3_ms=agent_3_ms,
                total_ms=total_ms,
            )
            query_logs.append(query_log)

        # Insert all sample queries
        session.add_all(query_logs)
        session.commit()

        print(f"Successfully seeded {len(query_logs)} sample queries.")


if __name__ == "__main__":
    seed_sample_queries()
