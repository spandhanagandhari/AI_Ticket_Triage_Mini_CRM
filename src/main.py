
import pandas as pd
import time
import argparse
from pathlib import Path
from ticket_classifier import classify_ticket


# ---------------------------------------
# 1. PROJECT FILE PATHS
# ---------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = PROJECT_DIR / "data" / "input_tickets.csv"
OUTPUT_FILE = PROJECT_DIR / "data" / "crm_output.csv"


# ---------------------------------------
# 2. RETRY CLASSIFICATION FUNCTION
# ---------------------------------------

def classify_with_retry(issue, ticket_id, max_attempts=3):

    for attempt in range(1, max_attempts + 1):

        try:
            print(f"AI classification attempt: {attempt}")

            result = classify_ticket(issue)

            if not isinstance(result, dict):
                raise ValueError("Invalid classification response.")

            required_fields = [
                "category",
                "priority",
                "suggested_reply"
            ]

            for field in required_fields:
                if not result.get(field):
                    raise ValueError(
                        f"Missing classification field: {field}"
                    )

            result["status"] = result.get(
                "status",
                "needs clarification"
                if result["category"] == "needs clarification"
                else "open"
            )

            return result

        except Exception as error:

            print(f"Attempt {attempt} failed for {ticket_id}")
            print(f"Error: {error}")

            if attempt < max_attempts:

                wait_time = 3 * (2 ** (attempt - 1))

                print(f"Retrying after {wait_time} seconds...")
                time.sleep(wait_time)

            else:
                print(f"All attempts failed for {ticket_id}")

    return None


# ---------------------------------------
# 3. LOAD PREVIOUS CLASSIFICATIONS
# ---------------------------------------

def load_previous_results():

    previous_results = {}

    if OUTPUT_FILE.exists():

        try:
            old_df = pd.read_csv(OUTPUT_FILE)

            required = [
                "ticket_id",
                "issue",
                "category",
                "priority",
                "status",
                "suggested_reply"
            ]

            if all(column in old_df.columns for column in required):

                for _, row in old_df.iterrows():

                    if (
                        row["status"] in ["open", "needs clarification"]
                        and row["category"] not in [
                            "unclassified",
                            "processing_error"
                        ]
                    ):

                        previous_results[str(row["ticket_id"])] = (
                            row.to_dict()
                        )

            print(
                f"\nPreviously successful tickets: "
                f"{len(previous_results)}"
            )

        except Exception as error:

            print(f"Could not read previous output: {error}")

    return previous_results


# ---------------------------------------
# 4. SAVE CRM RESULTS
# ---------------------------------------

def save_results(records):

    output_df = pd.DataFrame(records)

    output_df.to_csv(
        OUTPUT_FILE,
        index=False
    )


# ---------------------------------------
# 5. PROCESS CUSTOMER TICKETS
# ---------------------------------------

def process_tickets(force_reclassify=False):

    print("\n========================================")
    print("          AI TICKET TRIAGE CRM")
    print("========================================")

    if force_reclassify:
        print("\nMODE: FRESH GEMINI CLASSIFICATION")
    else:
        print("\nMODE: REUSE PREVIOUS SUCCESSFUL RESULTS")

    # Check input file
    if not INPUT_FILE.exists():

        print("\nERROR: Input CSV file not found.")
        return

    # Read input tickets
    try:
        tickets = pd.read_csv(INPUT_FILE)

    except Exception as error:
        print(f"ERROR reading input CSV: {error}")
        return

    required_columns = [
        "ticket_id",
        "customer_name",
        "issue"
    ]

    if not all(column in tickets.columns for column in required_columns):

        print("ERROR: Required columns are missing.")
        return

    print(f"\nTotal tickets received: {len(tickets)}")

    # Load previous results only when needed
    previous_results = {}

    if not force_reclassify:
        previous_results = load_previous_results()

    crm_records = []

    # -----------------------------------
    # PROCESS EACH TICKET
    # -----------------------------------

    for _, ticket in tickets.iterrows():

        ticket_id = str(ticket["ticket_id"]).strip()

        customer_name = (
            "Unknown"
            if pd.isna(ticket["customer_name"])
            else str(ticket["customer_name"]).strip()
        )

        issue = (
            ""
            if pd.isna(ticket["issue"])
            else str(ticket["issue"]).strip()
        )

        print("\n----------------------------------------")
        print(f"Processing Ticket: {ticket_id}")
        print(f"Customer: {customer_name}")
        print(f"Issue: {issue}")

        previous = previous_results.get(ticket_id)

        # -----------------------------------
        # REUSE PREVIOUS RESULT
        # -----------------------------------

        if (
            not force_reclassify
            and previous is not None
            and str(previous["issue"]).strip() == issue
        ):

            record = {
                "ticket_id": ticket_id,
                "customer_name": customer_name,
                "issue": issue,
                "category": previous["category"],
                "priority": previous["priority"],
                "status": previous["status"],
                "suggested_reply": previous["suggested_reply"]
            }

            print("\nUsing previously successful classification.")

        else:

            # -----------------------------------
            # HANDLE EMPTY CUSTOMER COMPLAINT
            # -----------------------------------

            if not issue:

                result = {
                    "category": "needs clarification",
                    "priority": "low",
                    "status": "needs clarification",
                    "suggested_reply": (
                        "Could you please describe your issue in more detail? "
                        "Please share the device name and what happens "
                        "when you try to use it."
                    )
                }

            else:

                # -----------------------------------
                # FRESH GEMINI CLASSIFICATION
                # -----------------------------------

                result = classify_with_retry(
                    issue,
                    ticket_id
                )

            # -----------------------------------
            # HANDLE CLASSIFICATION FAILURE
            # -----------------------------------

            if result is None:

                record = {
                    "ticket_id": ticket_id,
                    "customer_name": customer_name,
                    "issue": issue,
                    "category": "unclassified",
                    "priority": "low",
                    "status": "processing_error",
                    "suggested_reply": (
                        "We are unable to process your request right now. "
                        "Please try again later."
                    )
                }

            else:

                record = {
                    "ticket_id": ticket_id,
                    "customer_name": customer_name,
                    "issue": issue,
                    "category": result["category"],
                    "priority": result["priority"],
                    "status": result["status"],
                    "suggested_reply": result["suggested_reply"]
                }

                print("\nNew classification generated.")

        # Add record
        crm_records.append(record)

        print(f"Category: {record['category']}")
        print(f"Priority: {record['priority']}")
        print(f"Status: {record['status']}")

        # Save after every ticket
        save_results(crm_records)

    # ---------------------------------------
    # 6. FINAL CRM SUMMARY
    # ---------------------------------------

    final_df = pd.DataFrame(crm_records)

    successful = final_df["status"].isin(
        ["open", "needs clarification"]
    ).sum()

    failed = (
        final_df["status"] == "processing_error"
    ).sum()

    clarification = (
        final_df["status"] == "needs clarification"
    ).sum()

    print("\n========================================")
    print("          PROCESSING COMPLETED")
    print("========================================")

    print(f"Total tickets       : {len(final_df)}")
    print(f"Successfully handled: {successful}")
    print(f"Needs clarification : {clarification}")
    print(f"Processing errors   : {failed}")

    print(f"\nCRM file saved at:\n{OUTPUT_FILE}")

    print("\nFINAL CRM OUTPUT")
    print("----------------------------------------")

    print(final_df.to_string(index=False))

    print("\n========================================")


# ---------------------------------------
# 7. PROGRAM EXECUTION
# ---------------------------------------

if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="AI Ticket Triage CRM"
    )

    parser.add_argument(
        "--refresh",
        action="store_true",
        help="Generate fresh classifications using Gemini"
    )

    args = parser.parse_args()

    process_tickets(
        force_reclassify=args.refresh
    )
