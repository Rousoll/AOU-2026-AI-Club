
# 1. Import required libraries

import requests # For making API calls (if needed for advanced classification)
import pdfplumber  # For extracting text from PDF 
import docx        # For extracting text from DOCX
import os         # For file handling

import tkinter as tk    # For GUI file dialog
from tkinter import filedialog # For folder selection dialog
import random # For random sampling of files for classification

# 2. Extract text from PDF
# This function reads a PDF file and combines text from all pages
# It uses pdfplumber to open the PDF and loops through each page to extract text.
def extract_text_from_pdf(pdf_path):
    with pdfplumber.open(pdf_path) as pdf:
        return '\n'.join([page.extract_text() for page in pdf.pages if page.extract_text()])

# 3. Extract text from DOCX
# This function reads a DOCX file and combines text from all paragraphs
# It uses python-docx to open the DOCX and loops through each paragraph to extract text.
def extract_text_from_docx(docx_path):
    doc = docx.Document(docx_path)
    return '\n'.join([para.text for para in doc.paragraphs if para.text])

# 4. Classify document using a simple keyword-based classifier
# This function checks if certain keywords (like "invoice", "report", etc.) appear in the text.
# If a keyword is found, it assigns a label (e.g., "Finance", "Report").
# If no keyword matches, it labels the document as "Other".
def classify_document(text, api_key=None):
    keywords = {
        # Keywords : Labels
        "invoice": "Finance",
        "report": "Report",
        "resume": "Resume",
        "meeting notes": "Meeting Notes",
        "assignment": "Assignment",
        "research": "Research Paper",
        "contract": "Legal Document",
        "proposal": "Proposal",
        "letter": "Letter",
        "application": "Application",
    }
    text_lower = text.lower()
    for keyword, label in keywords.items():
        if keyword in text_lower:
            return f"Classified as: {label} (matched keyword: '{keyword}')"
    return "Classified as: Other (no keyword match)"

# This function is a placeholder for listing Gemini models (not used in this script)
def list_gemini_models(api_key):
  print("This function is no longer used as the classification is now local.")

  '''  api_key = 'YOUR_API_KEY_HERE'  # Replace with your actual API key if you want to use Gemini models
    headers = {"Authorization": f"Bearer {api_key}"}
    response = requests.get("https://api.gemini.com/v1/models", headers=headers)
    if response.status_code == 200:
        models = response.json()
        for model in models:
            print(f"Model ID: {model['id']}, Name: {model['name']}")
    else:
        print(f"Error fetching models: {response.status_code}") '''
  
    

# 5. Get classification emoji
# This function returns an emoji based on the classification label (e.g., 💰 for Finance, 📄 for Report, etc.)
# This makes the results more visual and engaging for students.
def get_classification_emoji(classification):
    if "Finance" in classification:
        return "💰"
    elif "Report" in classification:
        return "📄"
    elif "Resume" in classification:
        return "🧑‍💼"
    elif "Meeting Notes" in classification:
        return "📝"
    elif "Assignment" in classification:
        return "📚"
    elif "Research Paper" in classification:
        return "🔬"
    elif "Legal Document" in classification:
        return "⚖️"
    elif "Proposal" in classification:
        return "📑"
    elif "Letter" in classification:
        return "✉️"
    elif "Application" in classification:
        return "🗂️"
    elif "No text extracted" in classification:
        return "❓"
    else:
        return "❔"

# 6. Classify all PDF and DOCX files in a folder

# This function opens a window to select a folder, classifies all PDF and DOCX files, and displays results.
# Steps:
#   1. Folder Selection: Opens a dialog for the user to select a folder (if not provided).
#   2. File Filtering: Finds all PDF and DOCX files in the folder.
#   3. Random Sampling: Randomly selects up to 5 files for classification (to save time).
#   4. Text Extraction & Classification: For each file, extracts text, classifies, assigns emoji, and renames the file.
#   5. Results Display: Prints the classification results for each file in the terminal.
#   6. HTML Report: Generates a colored HTML report summarizing the results, saved in the parent folder.
def classify_folder(folder_path="Day 2/AI Agent/Pdf"):
    if folder_path is None:
        root = tk.Tk()
        root.withdraw()
        folder_path = filedialog.askdirectory(title="Select the documents folder")
    if not folder_path:
        print("No folder selected.")
        return
    files = [f for f in os.listdir(folder_path) if f.lower().endswith('.pdf') or f.lower().endswith('.docx')]
    if not files:
        print("No PDF or DOCX files found in the selected folder.")
        return
    random_files = random.sample(files, min(5, len(files)))
    results = []
    for filename in random_files:
        file_path = os.path.join(folder_path, filename)
        try:
            if filename.lower().endswith('.pdf'):
                text = extract_text_from_pdf(file_path)
                file_type = "PDF"
            elif filename.lower().endswith('.docx'):
                text = extract_text_from_docx(file_path)
                file_type = "DOCX"
            else:
                continue
            if not text.strip():
                classification = "No text extracted from this file."
            else:
                classification = classify_document(text)
            emoji = get_classification_emoji(classification)
            results.append({"filename": filename, "type": file_type, "classification": classification, "emoji": emoji})
            # Rename file to include emoji, type, and classification tag
            tag = f"[{file_type}][{classification.split(': ')[-1].split(' (')[0]}]"
            name, ext = os.path.splitext(filename)
            new_filename = f"{emoji}{name}_{tag}{ext}"
            new_file_path = os.path.join(folder_path, new_filename)
            os.rename(file_path, new_file_path)
        except Exception as e:
            results.append({"filename": filename, "type": file_type, "classification": f"Error processing {filename}: {e}", "emoji": "❌"})
    print("\nClassification Results:")
    for result in results:
        print(f"# {result['emoji']} {result['filename']} [{result['type']}]: {result['classification']}")
    print(f"\nProcessed {len(random_files)} random file(s) in folder: {folder_path}")
    # Generate colored HTML report in Day 2 folder
    html_path = os.path.join(os.path.dirname(folder_path), "classification_report.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write("<html><head><title>Document Classification Report</title></head><body>")
        f.write("<h2>Document Classification Report</h2><ul>")
        for result in results:
            color = "#4CAF50" if "Finance" in result["classification"] else \
                    "#2196F3" if "Report" in result["classification"] else \
                    "#FF9800" if "Resume" in result["classification"] else \
                    "#9C27B0" if "Meeting Notes" in result["classification"] else \
                    "#F44336" if "Assignment" in result["classification"] else \
                    "#607D8B" if "Research Paper" in result["classification"] else \
                    "#795548" if "Legal Document" in result["classification"] else \
                    "#00BCD4" if "Proposal" in result["classification"] else \
                    "#FFC107" if "Letter" in result["classification"] else \
                    "#8BC34A" if "Application" in result["classification"] else \
                    "#BDBDBD" if "No text extracted" in result["classification"] else "#333"
            f.write(f'<li style="color:{color};font-size:18px;margin-bottom:8px;">{result["emoji"]} <b>{result["filename"]}</b> [{result["type"]}]: {result["classification"]}</li>')
        f.write("</ul></body></html>")
    print(f"\nHTML report generated: {html_path}")

# 7. How to Use the Script
# - Run the script. It will prompt you to select a folder containing PDF and DOCX files.
# - The script will process up to 5 random files, classify them, and rename them with emojis and tags.
# - It will print the results in the terminal and generate a visual HTML report.

# 8. Why This Approach?
# - Simple and Fast: Uses keywords for quick classification—no need for internet or advanced AI.
# - Visual Feedback: Emojis and colored reports make it easy for students to see results.
# - Hands-On: Students can add more keywords or categories to improve the classifier.

# 9. How to Present to Students
# - Show the code structure: Explain each function and its purpose.
# - Demonstrate: Run the script, select a folder, and show the renamed files and HTML report.
# - Discuss Improvements: Ask students how they might make the classifier smarter (e.g., using machine learning, more keywords, or integrating with cloud AI).

if __name__ == "__main__":
    # Use the correct dataset folder for classification
    classify_folder("Day 2/AI Agent/Pdf")