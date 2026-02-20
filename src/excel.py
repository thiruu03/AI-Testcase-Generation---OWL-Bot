import pandas as pd
import datetime

def save_testcase_to_excel(testcase_text: str) -> str:
    """
    Converts the manual test case text into an Excel file.
    Returns the filename for download.
    """
    # Split the output into lines and then columns
    lines = [line.strip().split("|") for line in testcase_text.split("\n") if "|" in line]
    
    # Create DataFrame
    df = pd.DataFrame(lines, columns=["TestCaseID", "Description", "Steps", "Expected Result", "Actual Result", "Status"])
    
    # Save Excel file
    filename = f"manual_testcases_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    df.to_excel(filename, index=False)
    return filename
