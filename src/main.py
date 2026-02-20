import streamlit as st
import pandas as pd
from PyPDF2 import PdfReader
from docx import Document
import xml.etree.ElementTree as ET  # ✅ Added for XML
from generator import (
    generate_cucumber_testcase,
    generate_manual_testcase,
    generate_cucumber_answer,
    export_testcases_to_excel
)

st.set_page_config(page_title="Gemini TestCase Chatbot", layout="wide")
st.title("🦉 Owlbot - TestCase Chatbot")



# Maintain chat history
if "history" not in st.session_state:
    st.session_state.history = []

# Store uploaded file content
if "file_context" not in st.session_state:
    st.session_state.file_context = ""

# File uploader (✅ Added XML)
uploaded_file = st.file_uploader(
    "📂 Upload a file (TXT, PDF, DOCX, XLSX, XML)",
    type=["txt", "pdf", "docx", "xlsx", "xml"]
)

if uploaded_file:
    file_text = ""
    if uploaded_file.type == "text/plain":
        file_text = uploaded_file.read().decode("utf-8")

    elif uploaded_file.type == "application/pdf":
        pdf_reader = PdfReader(uploaded_file)
        file_text = "\n".join([page.extract_text() for page in pdf_reader.pages if page.extract_text()])

    elif uploaded_file.type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
        doc = Document(uploaded_file)
        file_text = "\n".join([para.text for para in doc.paragraphs])

    elif uploaded_file.type == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet":
        df = pd.read_excel(uploaded_file)
        file_text = df.to_string()

    elif uploaded_file.type == "text/xml" or uploaded_file.name.endswith(".xml"):  # ✅ XML Handling
            xml_content = uploaded_file.read().decode("utf-8")  # Read as text
            root = ET.fromstring(xml_content)  # Parse from string
            # Convert XML to pretty text
            file_text = ET.tostring(root, encoding="utf-8").decode("utf-8")


    st.session_state.file_context = file_text
    st.success("✅ File uploaded and processed!")

# Keywords for insurance
insurance_keywords = ["policy", "premium", "claim", "coverage", "insurance"]

# Chat input
user_input = st.chat_input("Enter your request:")

if user_input:
    user_lower = user_input.lower()
    context = st.session_state.file_context

    # Save user input
    st.session_state.history.append({"role": "user", "content": user_input})

    # Append file context to query if available
    query_with_context = user_input
    if context:
        query_with_context += f"\n\nFile Context:\n{context}"

    if "generate manual testcase"  in user_lower:
        with st.spinner("Generating manual test cases..."):
            testcases = generate_manual_testcase(query_with_context)
            st.session_state.history.append({"role": "assistant", "content": testcases})

    elif "generate automated testcase" in user_lower:
        with st.spinner("Generating cucumber test case..."):
            output = generate_cucumber_testcase(query_with_context)
            st.session_state.history.append({"role": "assistant", "content": output})

    else:
        if context:  # ✅ If a file is uploaded, analyze it regardless of insurance keywords
            with st.spinner("Analyzing uploaded file and generating answer..."):
                output = generate_cucumber_answer(query_with_context)
                st.session_state.history.append({"role": "assistant", "content": output})
        elif any(word in user_lower for word in insurance_keywords):
            with st.spinner("Explaining insurance terms..."):
                output = generate_cucumber_answer(user_input)
                st.session_state.history.append({"role": "assistant", "content": output})
        else:
            st.session_state.history.append({
                "role": "assistant",
                "content": "⚠️ Please ask insurance-related questions or upload a file for analysis."
            })

# Display chat history
for i, msg in enumerate(st.session_state.history):
    if msg["role"] == "user":
        st.chat_message("user").markdown(msg["content"])
    else:
        if isinstance(msg["content"], list):  # Manual test cases
            df = pd.DataFrame(msg["content"])
            st.chat_message("assistant").dataframe(df)

            excel_data = export_testcases_to_excel(msg["content"])
            st.download_button(
                label=f"📥 Download Manual Test Cases {i//2 + 1} (Excel)",
                data=excel_data,
                file_name=f"manual_testcases_{i//2 + 1}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

        elif isinstance(msg["content"], str) and msg["content"].startswith("Feature:"):
            st.chat_message("assistant").code(msg["content"], language="gherkin")
            st.download_button(
                label=f"📥 Download Cucumber Test Case {i//2 + 1} (.feature)",
                data=msg["content"],
                file_name=f"testcase_{i//2 + 1}.feature",
                mime="text/plain"
            )

        else:
            st.chat_message("assistant").markdown(msg["content"])
