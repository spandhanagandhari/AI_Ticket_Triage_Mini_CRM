# AI Ticket Triage Mini CRM

## Project Overview

AI Ticket Triage Mini CRM is a Python-based customer support ticket classification system powered by the Google Gemini API.

It automatically analyses customer issues, classifies them into predefined categories, assigns priority levels, identifies vague complaints that need clarification, and generates suggested customer replies.

The project also provides a Streamlit dashboard to manage and monitor customer support tickets.

## Key Features

- **AI-based Ticket Classification:** Classifies customer issues into Hardware, Connectivity, Software, and Billing categories.
- **Priority Detection:** Assigns High, Medium, or Low priority.
- **Vague Ticket Detection:** Identifies unclear customer complaints and marks them as requiring clarification.
- **Suggested Replies:** Generates suggested responses for customer support tickets.
- **Batch Processing:** Processes multiple tickets from a CSV input file.
- **Retry Handling:** Retries classification when an API request fails.
- **Result Caching:** Reuses previously classified tickets when their issue has not changed.
- **Accuracy Evaluation:** Compares AI predictions against manually assigned labels.
- **CRM Dashboard:** Displays ticket statistics, classifications, priorities, and ticket details.

## Technologies Used

- Python
- Google Gemini API
- Google GenAI SDK
- Pandas
- Streamlit
- CSV

## Project Structure

```text
AI_Ticket_Triage_Mini_CRM/
│
├── src/
│   ├── ticket_classifier.py
│   ├── main.py
│   ├── evaluate_accuracy.py
│   ├── test_classifier.py
│   ├── test_gemini.py
│   └── utils.py
│
├── data/
│   ├── input_tickets.csv
│   ├── crm_output.csv
│   └── accuracy_report.csv
│
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd AI_Ticket_Triage_Mini_CRM
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\Activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the Gemini API key

Create a `.env` file in the project root directory and add:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Replace the placeholder with your own Gemini API key.

**Important:** Never upload your actual `.env` file or API key to GitHub.

## How to Run the Project

### Batch Ticket Classification

Run:

```bash
python src/main.py
```

This reads customer tickets from `data/input_tickets.csv`, classifies them, and saves the results to `data/crm_output.csv`.

To classify all tickets again using fresh API requests, run:

```bash
python src/main.py --refresh
```

### Launch the CRM Dashboard

Run:

```bash
python -m streamlit run app.py
```

The dashboard provides:

- Ticket statistics
- Category-wise ticket distribution
- Priority-wise ticket distribution
- New ticket classification
- Ticket search and management

### Evaluate Classification Accuracy

Run:

```bash
python src/evaluate_accuracy.py
```

The evaluation script compares AI-generated categories and priorities with manually assigned labels and generates `data/accuracy_report.csv`.
## Accuracy Evaluation Results

The system's classification performance is evaluated by comparing AI predictions against manually assigned ticket labels.

The evaluation measures:
- Category Accuracy
- Priority Accuracy
- Overall Accuracy

## Accuracy Evaluation Results

The classification performance was evaluated by comparing AI-generated predictions against manually assigned category and priority labels.

### Evaluation Results

Evaluation Metric 
Category Accuracy 
    Correct Predictions 14/14 
    Accuracy  100.00% 
Priority Accuracy 
    Correct Predictions 14/14 
    Accuracy 100.00% 
Overall Exact-Match Accuracy 
    Correct Predictions 14/14 
    Accuracy 100.00% 

Total input tickets: 15
Tickets evaluated: 14
Tickets excluded: 1 (T015)
Incorrect classifications: 0

Excluded Ticket: T015 contained the vague complaint "It is not working" without manually assigned category or priority labels. It was excluded from accuracy calculations and handled as a clarification case.

*Evaluation report: `data/accuracy_report.csv`

**Note:** These results represent the current sample dataset and do not guarantee the same accuracy on unseen customer tickets.

## Output

The system generates:

- `crm_output.csv` – classified ticket records and suggested replies.
- `accuracy_report.csv` – comparison of AI predictions with manually assigned labels.

## Future Improvements

- Integrate a database such as SQLite or PostgreSQL.
- Improve classification using a larger and more diverse labelled dataset.
- Add ticket editing and deletion features.
- Introduce user authentication and role-based access.
- Add advanced reporting and analytics.

## Assessment Summary (5-Line Note)

1. **Accuracy Result:** Achieved 100% category accuracy, 100% priority accuracy, and 100% overall exact-match accuracy on 14 evaluated tickets.
2. **Evaluation:** All 14 labelled tickets were correctly classified, with zero incorrect predictions.
3. **Failure Case:** T015 contained the vague complaint "It is not working" without sufficient information for classification, so it was marked for clarification and excluded from accuracy evaluation.
4. **Edge-Case Handling:** The system identifies vague customer complaints and marks them as requiring clarification instead of making an unreliable prediction.
5. **Improvement Idea:** Test the classifier with a larger, more diverse, independently labelled dataset to improve reliability and generalization.

## Author

Developed as an AI-powered customer support ticket triage and mini CRM assessment project.