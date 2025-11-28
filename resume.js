const form = document.getElementById('resumeForm');
const statusDiv = document.getElementById('status');

function showStatus(message, isSuccess) {
    statusDiv.style.display = "block";
    statusDiv.textContent = message;
    statusDiv.className = 'status ' + (isSuccess ? 'success' : 'error');
}

form.addEventListener('submit', function(event) {
    event.preventDefault();

    const subject = document.getElementById('subject').value.trim();
    const recipients = document.getElementById('recipients').value.split(',').map(r => r.trim()).filter(r => r);
    const body = document.getElementById('body').value.trim();
    const fileInput = document.getElementById('file');
    const file = fileInput.files[0];

    if (!file) {
        showStatus("לא נבחר קובץ.", false);
        return;
    }

    const formData = new FormData();
    formData.append("subject", subject);
    formData.append("body", body);
    formData.append("recipients", recipients.join(","));
    formData.append("file", file);

    fetch("/upload_resume", {
        method: "POST",
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showStatus("הטופס נשלח בהצלחה!", true);
            form.reset();
            setTimeout(() => statusDiv.style.display = "none", 3000);
        } else {
            showStatus(data.error || "שגיאה בשליחת הקובץ.", false);
        }
    })
    .catch(error => {
        console.error(error);
        showStatus("שגיאה בשליחת הקובץ.", false);
    });
});
