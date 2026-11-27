
import pandas as pd
from pathlib import Path


# ---------------------------------------
# 1. DEFINE FILE PATHS
# ---------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = PROJECT_DIR / "data" / "input_tickets.csv"
OUTPUT_FILE = PROJECT_DIR / "data" / "crm_output.csv"
REPORT_FILE = PROJECT_DIR / "data" / "accuracy_report.csv"


# ---------------------------------------
# 2. LOAD INPUT AND OUTPUT DATA
# ---------------------------------------

def evaluate_accuracy():

    print("\n========================================")
    print("       AI CLASSIFICATION ACCURACY")
    print("========================================")

    manual_df = pd.read_csv(INPUT_FILE)
    ai_df = pd.read_csv(OUTPUT_FILE)

    # Select reference labels
    manual_df = manual_df[
        [
            "ticket_id",
            "manual_category",
            "manual_priority"
        ]
    ]

    # Select AI predictions
    ai_df = ai_df[
        [
            "ticket_id",
            "category",
            "priority",
            "status"
        ]
    ]

    # Merge using ticket ID
    comparison = pd.merge(
        manual_df,
        ai_df,
        on="ticket_id",
        how="left",
        validate="one_to_one"
    )

    # -----------------------------------
    # 3. REMOVE VAGUE TICKETS
    # -----------------------------------

    comparison["manual_category"] = (
        comparison["manual_category"]
        .fillna("")
        .astype(str)
        .str.strip()
        .str.lower()
    )

    comparison["manual_priority"] = (
        comparison["manual_priority"]
        .fillna("")
        .astype(str)
        .str.strip()
        .str.lower()
    )

    # Only tickets with both manual labels
    # are included in accuracy calculation.
    valid_data = comparison[
        (comparison["manual_category"] != "")
        & (comparison["manual_priority"] != "")
    ].copy()

    # -----------------------------------
    # 4. NORMALIZE AI PREDICTIONS
    # -----------------------------------

    for column in ["category", "priority", "status"]:

        valid_data[column] = (
            valid_data[column]
            .fillna("")
            .astype(str)
            .str.strip()
            .str.lower()
        )

    # -----------------------------------
    # 5. COMPARE MANUAL AND AI RESULTS
    # -----------------------------------

    valid_data["category_correct"] = (
        valid_data["manual_category"]
        == valid_data["category"]
    )

    valid_data["priority_correct"] = (
        valid_data["manual_priority"]
        == valid_data["priority"]
    )

    valid_data["overall_correct"] = (
        valid_data["category_correct"]
        & valid_data["priority_correct"]
    )

    # -----------------------------------
    # 6. CALCULATE ACCURACY
    # -----------------------------------

    total = len(valid_data)

    if total == 0:

        print("No valid tickets available for evaluation.")
        return

    category_correct = int(
        valid_data["category_correct"].sum()
    )

    priority_correct = int(
        valid_data["priority_correct"].sum()
    )

    overall_correct = int(
        valid_data["overall_correct"].sum()
    )

    category_accuracy = (
        category_correct / total
    ) * 100

    priority_accuracy = (
        priority_correct / total
    ) * 100

    overall_accuracy = (
        overall_correct / total
    ) * 100

    # -----------------------------------
    # 7. DISPLAY RESULTS
    # -----------------------------------

    print("\nTOTAL EVALUATED TICKETS:", total)

    print("\nCATEGORY ACCURACY")
    print(f"Correct: {category_correct}/{total}")
    print(f"Accuracy: {category_accuracy:.2f}%")

    print("\nPRIORITY ACCURACY")
    print(f"Correct: {priority_correct}/{total}")
    print(f"Accuracy: {priority_accuracy:.2f}%")

    print("\nOVERALL EXACT-MATCH ACCURACY")
    print(f"Correct: {overall_correct}/{total}")
    print(f"Accuracy: {overall_accuracy:.2f}%")

    print("\n========================================")
    print("       TICKET-WISE COMPARISON")
    print("========================================")

    display_columns = [
        "ticket_id",
        "manual_category",
        "category",
        "manual_priority",
        "priority",
        "category_correct",
        "priority_correct",
        "overall_correct"
    ]

    print(
        valid_data[display_columns].to_string(index=False)
    )

    # -----------------------------------
    # 8. DISPLAY INCORRECT PREDICTIONS
    # -----------------------------------

    incorrect = valid_data[
        ~valid_data["overall_correct"]
    ]

    print("\nINCORRECT OR PARTIALLY INCORRECT TICKETS")

    if incorrect.empty:

        print("All evaluated tickets were classified correctly.")

    else:

        print(
            incorrect[display_columns].to_string(index=False)
        )

    # -----------------------------------
    # 9. SAVE ACCURACY REPORT
    # -----------------------------------

    valid_data.to_csv(
        REPORT_FILE,
        index=False
    )

    print("\nAccuracy report saved successfully!")

    print(f"Report location: {REPORT_FILE}")

    print("\n========================================")


# ---------------------------------------
# 10. EXECUTE PROGRAM
# ---------------------------------------

if __name__ == "__main__":

    evaluate_accuracy()
