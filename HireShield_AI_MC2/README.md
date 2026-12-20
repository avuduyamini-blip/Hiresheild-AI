# HireShield AI — MC-2 build

**Team:** The TrustForge · HWA26-ZBRX · Team 28  
**Milestone:** MC-2 — R1 and R2

## What is included
- R1: paste offer text, submit a job URL string, or upload a screenshot for OCR.
- Risk score (0–100), genuine/suspicious/fake screening verdict and explanations for configured red flags.
- Cybercrime portal and 1930 reporting links.
- R2: TF-IDF + Logistic Regression training pipeline, top-five model features, held-out evaluation metrics and separate India-only evaluation output.
- Borderline score (40–60) is explicitly marked for a second review. The current build logs a local fallback; it is **not an LLM integration**.

## Run on Windows PowerShell
1. Open a terminal in the `backend` folder.
2. Create and activate a virtual environment:
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
3. Install packages:
   ```powershell
   pip install -r requirements.txt
   ```
4. Start the application:
   ```powershell
   uvicorn main:app --reload
   ```
5. Open `http://127.0.0.1:8000`.

If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal, then activate again. Do not type the `PS C:\...>` prompt itself.

## OCR setup
Install the Tesseract OCR application separately and make sure it is on PATH. Python packages Pillow and pytesseract are in requirements.txt. If OCR is unavailable, paste the offer text into the text box.

## Train the R2 model
Prepare `backend/data/job_messages.csv` with columns:
```csv
text,label
"Example job offer text",0
"Example scam offer text",1
```
Use label `0` for genuine and `1` for scam/suspicious. Combine the public EMSCAD dataset with at least 150 Indian job messages collected and labelled by your team. Remove personal information and use only permitted/public or consented data. Keep a separate India-only held-out test CSV at `backend/data/indian_job_messages.csv`.

From the `backend` folder:
```powershell
python train_model.py --data data/job_messages.csv --indian-data data/indian_job_messages.csv
```
This creates:
- `backend/models/offer_model.joblib`
- `backend/models/evaluation.json`
- `backend/models/indian_evaluation.json`

The app loads the trained model automatically when the model file exists. The supplied CSV is only a tiny development example so the app can be tested; it is **not** enough to claim F1 ≥ 0.85 or Indian-scam performance. Report only the metrics produced by your properly held-out real dataset.

## MC-2 demo sequence
1. Start the app and open the home page.
2. Paste a safe sample message with a registration fee and free-mail recruiter; run analysis and explain the highlighted flags.
3. Paste a normal-looking offer with official application process; explain that no red flags is not proof of legitimacy.
4. Upload a screenshot to demonstrate OCR (requires Tesseract installed).
5. Show the training script and real evaluation JSON after your team dataset is ready.
6. Explain the model's top five TF-IDF features and show the India-only metrics separately.

## Important honest-demo notes
- This is a screening aid, not a guarantee or legal determination.
- URL text is analysed as a URL string; this demo does not crawl external job pages.
- The current borderline review is a local fallback, not a connected LLM second opinion.
- No real personal data, payment, or credentials should be entered.
- Do not claim the MC-2 dataset or target metrics are complete until your team has supplied and evaluated the required data.
