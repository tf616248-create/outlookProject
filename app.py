from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import tempfile
import pythoncom
import win32com.client as win32

app = Flask(__name__)
CORS(app)  # מאפשר גישה מכל מקור

# שרת את ה-HTML
@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

# שרת JS
@app.route('/resume.js')
def js():
    return send_from_directory('.', 'resume.js')

# קבלת הטופס והקובץ
@app.route('/upload_resume', methods=['POST'])
def upload_resume():
    if 'file' not in request.files:
        return jsonify({"error": "לא נבחר קובץ"}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "לא נבחר קובץ"}), 400

    subject = request.form.get('subject', '')
    body = request.form.get('body', '')
    recipients_raw = request.form.get('recipients', '')
    recipients = [r.strip() for r in recipients_raw.split(',') if r.strip()]

    # שמירה זמנית של הקובץ
    temp_folder = os.path.join(tempfile.gettempdir(), "OutlookDrafts")
    os.makedirs(temp_folder, exist_ok=True)
    file_path = os.path.join(temp_folder, file.filename)
    file.save(file_path)

    try:
        # אתחול COM לכל Thread
        pythoncom.CoInitialize()
        try:
            # יצירת טיוטות Outlook
            outlook = win32.Dispatch('Outlook.Application')
            for recipient in recipients:
                mail = outlook.CreateItem(0)  # 0 = olMailItem
                mail.To = recipient
                mail.Subject = subject
                mail.Body = body
                mail.Attachments.Add(file_path)
                mail.Display(False)
        finally:
            pythoncom.CoUninitialize()

        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
