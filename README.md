# 🚀 Job-Right Extractor

Automate job extraction from JobRight.ai and log results to Activity Log.

---

## ⚡ Quick Start

1. **Install Dependencies**:

   ```bash
   pip install -r requirements.txt
   playwright install chromium
   ```

2. **Configure Credentials**:
   Create a `.env` file in the main folder:

   ```env
   # JobRight
   JOBRIGHT_EMAIL=your_email@gmail.com
   JOBRIGHT_PASSWORD=your_password

   # WBL Dashboard
   WBL_API_URL=https://whitebox-learning.com/api
   WBL_EMAIL=your_wbl_email@gmail.com
   WBL_PASSWORD=your_wbl_password
   ```

3. **Run the Bot**:
   ```bash
   python main.py
   ```

---

## ⚙️ Customization

Edit `config.py` to change:

- **Keywords**: Search terms (e.g., "Software Engineer")
- **Location**: Target city or remote
- **Headless Mode**: Set to `True` for silent running

---

## 📁 Files

- `main.py`: Main automation script
- `config.py`: Search settings
- `jobs.json`: Saved results
- `.env`: Private passwords (keep this safe!)

---

## 🔒 Security

Your `.env` file is hidden from Git. Never share it publicly.
