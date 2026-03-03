# AutoFill AI - Job Application Automation Agent

An AI-powered automation agent that automatically fills job application forms when provided with a job posting URL and candidate resume/details.

## Features

- 🤖 **Automated Form Filling**: Automatically detects and fills job application forms
- 👤 **Profile Management**: Create, edit, and manage multiple candidate profiles
- 🌐 **Browser Automation**: Uses Playwright for reliable browser automation
- 📝 **Smart Field Mapping**: AI-powered field detection and mapping
- 📋 **Application History**: Track all filled applications
- 🎨 **Modern GUI**: Clean, dark-themed user interface

## Installation

1. **Install Python Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Install Playwright Browsers**:
   ```bash
   playwright install chromium
   ```

## Usage

1. **Run the Application**:
   ```bash
   python main.py
   ```

2. **Setup Your Profile**:
   - Click "Edit Profile" to enter your details
   - Or click "New Profile" to create a new candidate profile
   - Fill in your personal information, resume path, etc.

3. **Fill a Job Application**:
   - Paste the job application URL in the input field
   - Select your candidate profile from the dropdown
   - Click "Start Automation"
   - The agent will open a browser, navigate to the URL, and fill the form automatically

## Profile Fields

The agent supports the following profile fields:
- First Name, Last Name, Full Name
- Email Address, Phone Number
- Address (Street, City, State, ZIP, Country)
- LinkedIn URL, GitHub URL, Portfolio Website
- Current Company, Job Title
- Education (University, Degree, Field of Study)
- Skills (comma-separated)
- Resume File Path
- Cover Letter
- Additional Notes

## Field Mapping

The agent uses intelligent field mapping to detect form fields:
- Name variations: "First Name", "FirstName", "Given Name", etc.
- Email: "Email", "Email Address", "E-mail"
- Phone: "Phone", "Phone Number", "Telephone", "Mobile"
- And many more...

## Requirements

- Python 3.8+
- Windows/macOS/Linux
- Chromium browser (installed via Playwright)

## License

MIT License

