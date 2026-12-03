# PRODIGY_CS_04 – Ethical Consent-Based Keylogger Demonstration

**Internship Reference:** Prodigy Infotech – Cyber Security Internship  
**Task Number:** Task 04 (`PRODIGY_CS_04`)

---

## 1. Project Objective
Demonstrate how keystroke event capture works in a strictly controlled, transparent, consent-based educational sandbox without creating spyware or system-wide surveillance behavior.

## 2. Task Description
The application attaches JavaScript keyboard event listeners exclusively to a single dedicated test input area inside the browser and sends only non-content metadata (key identifier, timestamp, and session ID) to a Python Flask backend when explicit user consent is granted and recording is active.

## 3. Features
- Clear educational explanation and ethical safeguard summary
- Mandatory **explicit consent checkbox** before recording can start
- Continuously visible **RECORDING ACTIVE / RECORDING STOPPED** status badge
- **Start Recording** and immediate **Stop Recording** controls
- Dedicated test input area plus an explicit unmonitored outside input field to demonstrate strict scoping
- Live keystroke event table recording **key identifiers** (e.g., `KeyA`, `Enter`), **UTC timestamps**, and **session ID**—never typed message strings by default
- **Save Log to File**, **Export Log (JSON)**, and **Clear Log** controls

## 4. Technologies Used
- Python 3.11+ (tested on Python 3.12.4)
- Flask
- HTML5, CSS3, JavaScript (element-scoped `keydown` listener)
- Pytest

## 5. Project Structure
```text
PRODIGY_CS_04/
├── main.py
├── keylogger_demo.py
├── requirements.txt
├── .gitignore
├── README.md
├── templates/
│   └── index.html
├── static/
│   └── styles.css
├── tests/
│   └── test_keylogger_demo.py
├── logs/
└── screenshots/
    └── keylogger_demo_ui.png
```

## 6. Installation Instructions (Windows PowerShell)
```powershell
git clone https://github.com/<your-username>/PRODIGY_CS_04.git
cd PRODIGY_CS_04
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

## 7. Dependency Installation (Windows PowerShell)
```powershell
pip install -r requirements.txt
```

## 8. Execution Commands (Windows PowerShell)
```powershell
python main.py
```
Then open `http://127.0.0.1:5004` in your browser.

## 9. Usage Instructions
1. Check the explicit consent checkbox to enable **Start Recording**.
2. Click **Start Recording**; the top indicator switches to **RECORDING ACTIVE**.
3. Type inside the **Dedicated Test Input Area** to view live sanitized key identifier events.
4. Optionally type in the **Outside Input Field** to verify events outside the sandbox are never captured.
5. Click **Stop Recording** at any time, and use **Save Log to File**, **Export Log (JSON)**, or **Clear Log** as needed.

## 10. Testing Instructions (Windows PowerShell)
```powershell
python -m pytest -v
```
Tests verify consent enforcement, rejection of events outside the dedicated input element, rejection after stopping, non-content key identifier sanitization, log saving/exporting, and log clearing.

## 11. Screenshots
![PRODIGY_CS_04 Ethical Keylogger Demonstration](screenshots/keylogger_demo_ui.png)

## 12. Limitations
- Intentionally restricted to a single browser `<textarea>` element; does not capture OS-level or cross-tab keyboard activity.
- Does not record full typed sentences or passwords by design.

## 13. Ethical Considerations
- Unauthorized keylogging is invasive, unethical, and illegal in most jurisdictions.
- This project strictly prohibits system-wide hooks, background/stealth execution, persistence mechanisms, and clipboard/password capture, serving solely as a transparent educational demonstration of browser event scoping and consent controls.
