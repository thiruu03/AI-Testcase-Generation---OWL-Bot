import io
import google.generativeai as genai
import pandas as pd
from dotenv import load_dotenv
import os

# Load API key
load_dotenv()
genai.configure(api_key= "AIzaSyDYY86Tbr4DOZWC17VekHqqvx3psxOdEIs")

# ----------------------------
# Generate Cucumber Test Case
# ----------------------------
def generate_cucumber_testcase(user_query: str) -> str:
    prompt = f"""
    You are a QA Test Case Generator.
    Based on the request, generate a Gherkin Cucumber test case (.feature file).
    The output should ONLY be in valid Gherkin syntax.

    User Request:
    {user_query}

    Example format:
    Feature: <Feature name>
      Scenario: <Scenario name>
        Given ...
        When ...
        Then ...
    """
    model = genai.GenerativeModel("gemini-2.5-flash")
    response = model.generate_content(prompt)
    return response.text

# ----------------------------
# Explain Insurance Query
# ----------------------------
def generate_cucumber_answer(user_query: str) -> str:
    prompt = f"""
    You are an Insurance Expert.
    Explain clearly about the insurance terms found in the query.

    User Request:
    {user_query}
    """
    model = genai.GenerativeModel("gemini-2.5-flash")
    response = model.generate_content(prompt)
    return response.text

# ----------------------------
# Generate Manual Test Cases
# ----------------------------
def generate_manual_testcase(user_query: str):
    prompt = f"""
    You are a QA Test Case Generator.
    Based on the user query, generate at least 3 detailed manual test cases.

    STRICT FORMAT: Return the output ONLY as valid JSON (no explanations, no markdown).
    JSON structure:
    [
      {{
        "Test Case ID": "TC_001",
        "Test Scenario": "Scenario description",
        "Preconditions": "Any setup required",
        "Test Steps": "Step 1, Step 2...",
        "Expected Result": "What should happen",
        "Actual Result": "To be tested",
        "Status": "Not Executed"
      }},
      ...
    ]

    Rules:
    - Always generate 3 to 5 test cases minimum.
    - Use IDs like TC_001, TC_002...
    - "Actual Result" should always be "To be tested".
    - "Status" should always be "Not Executed".

    User Request:
    {user_query}
    """

    model = genai.GenerativeModel("gemini-2.5-flash")
    response = model.generate_content(prompt)

    testcases = []
    try:
        # Load JSON directly
        import json
        testcases = json.loads(response.text)
    except Exception:
        testcases = [{"Error": "Parsing failed", "Response": response.text}]

    return testcases


# ----------------------------
# Export to Excel
# ----------------------------
def export_testcases_to_excel(testcases):
    df = pd.DataFrame(testcases)
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="xlsxwriter") as writer:
        df.to_excel(writer, index=False, sheet_name="TestCases")
    buffer.seek(0)
    return buffer
