from docx import Document

# Create a new document
doc = Document()

# Title
doc.add_heading('Flask E-Commerce App - Submission', 0)

# GitHub link
doc.add_paragraph("GitHub Repository Link:")
doc.add_paragraph("https://github.com/ratnaprabhajagtap1102/Flask-Ecommerce-App")

# Instructions
doc.add_heading("How to Run the Project", level=1)
doc.add_paragraph("1. Clone the repository")
doc.add_paragraph("   git clone https://github.com/ratnaprabhajagtap1102/Flask-Ecommerce-App.git")
doc.add_paragraph("2. Navigate to project folder")
doc.add_paragraph("   cd ECOMMERCE_APP")
doc.add_paragraph("3. Create a virtual environment")
doc.add_paragraph("   python -m venv venv")
doc.add_paragraph("4. Activate the virtual environment")
doc.add_paragraph("   - Windows: venv\\Scripts\\activate")
doc.add_paragraph("   - Mac/Linux: source venv/bin/activate")
doc.add_paragraph("5. Install dependencies")
doc.add_paragraph("   pip install -r requirements.txt")
doc.add_paragraph("6. Run the app")
doc.add_paragraph("   flask run")
doc.add_paragraph("7. Open browser at http://127.0.0.1:5000/")

# Save the doc
doc.save("Flask_Ecommerce_Submission.docx")

print("Submission doc created successfully!")
