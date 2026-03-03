"""
AI Job Application Automation Agent
Automatically fills job application forms with candidate details
"""

import customtkinter as ctk
from tkinter import messagebox, filedialog
import json
import os
import datetime
import threading
import time
import re
from pathlib import Path
from playwright.sync_api import sync_playwright

# Configure appearance
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("dark-blue")

# Configuration
APP_TITLE = "AutoFill AI - Job Application Agent"
APP_VERSION = "1.0.0"
PROFILES_DIR = Path("profiles")
LOGS_DIR = Path("logs")
SCREENSHOTS_DIR = Path("screenshots")

# Color scheme
COLORS = {
    "primary": "#1E3A5F",
    "secondary": "#2E5077",
    "accent": "#4ECDC4",
    "background": "#0D1B2A",
    "success": "#2ECC71",
    "error": "#E74C3C",
    "warning": "#F39C12",
    "text": "#FFFFFF",
    "text_secondary": "#B0B0B0"
}

# Field mapping dictionary - maps form field keywords to profile fields
FIELD_MAPPINGS = {
    # Name fields
    "first name": "first_name",
    "firstname": "first_name",
    "fname": "first_name",
    "given name": "first_name",
    "last name": "last_name",
    "lastname": "last_name",
    "lname": "last_name",
    "surname": "last_name",
    "family name": "last_name",
    "full name": "full_name",
    "name": "full_name",
    
    # Email fields
    "email": "email",
    "email address": "email",
    "e-mail": "email",
    "mail": "email",
    
    # Phone fields
    "phone": "phone",
    "phone number": "phone",
    "telephone": "phone",
    "mobile": "phone",
    "cell": "phone",
    "contact number": "phone",
    
    # Location fields
    "address": "address",
    "street": "address",
    "city": "city",
    "state": "state",
    "province": "state",
    "zip": "zip_code",
    "zip code": "zip_code",
    "postal code": "zip_code",
    "country": "country",
    
    # Links
    "linkedin": "linkedin_url",
    "linked in": "linkedin_url",
    "github": "github_url",
    "git hub": "github_url",
    "portfolio": "portfolio_url",
    "website": "portfolio_url",
    "personal website": "portfolio_url",
    
    # Work experience
    "company": "company",
    "employer": "company",
    "organization": "company",
    "job title": "job_title",
    "title": "job_title",
    "position": "job_title",
    "role": "job_title",
    "work experience": "work_experience",
    "years of experience": "years_experience",
    
    # Education
    "university": "education",
    "college": "education",
    "school": "education",
    "degree": "degree",
    "education": "education",
    "field of study": "field_of_study",
    "major": "field_of_study",
    "graduation date": "graduation_date",
    "graduated": "graduation_date",
    
    # Skills
    "skills": "skills",
    "technical skills": "skills",
    " competencies": "skills",
    
    # Resume
    "resume": "resume",
    "cv": "resume",
    "curriculum vitae": "resume",
    "upload resume": "resume",
    "attach resume": "resume",
    
    # Additional
    "notes": "notes",
    "comments": "notes",
    "cover letter": "cover_letter",
    "availability": "availability",
    "start date": "start_date",
    "expected salary": "salary",
    "salary": "salary",
    "notice period": "notice_period",
}


class CandidateProfile:
    """Represents a candidate's profile with their details"""
    
    def __init__(self):
        self.first_name = ""
        self.last_name = ""
        self.full_name = ""
        self.email = ""
        self.phone = ""
        self.address = ""
        self.city = ""
        self.state = ""
        self.zip_code = ""
        self.country = "United States"
        self.linkedin_url = ""
        self.github_url = ""
        self.portfolio_url = ""
        self.company = ""
        self.job_title = ""
        self.work_experience = ""
        self.years_experience = ""
        self.education = ""
        self.degree = ""
        self.field_of_study = ""
        self.graduation_date = ""
        self.skills = ""
        self.resume = ""
        self.cover_letter = ""
        self.notes = ""
        self.availability = ""
        self.salary = ""
        self.notice_period = ""
    
    def to_dict(self):
        return {
            "first_name": self.first_name,
            "last_name": self.last_name,
            "full_name": self.full_name,
            "email": self.email,
            "phone": self.phone,
            "address": self.address,
            "city": self.city,
            "state": self.state,
            "zip_code": self.zip_code,
            "country": self.country,
            "linkedin_url": self.linkedin_url,
            "github_url": self.github_url,
            "portfolio_url": self.portfolio_url,
            "company": self.company,
            "job_title": self.job_title,
            "work_experience": self.work_experience,
            "years_experience": self.years_experience,
            "education": self.education,
            "degree": self.degree,
            "field_of_study": self.field_of_study,
            "graduation_date": self.graduation_date,
            "skills": self.skills,
            "resume": self.resume,
            "cover_letter": self.cover_letter,
            "notes": self.notes,
            "availability": self.availability,
            "salary": self.salary,
            "notice_period": self.notice_period,
        }
    
    @classmethod
    def from_dict(cls, data):
        profile = cls()
        for key, value in data.items():
            if hasattr(profile, key):
                setattr(profile, key, value)
        # Update full_name if not set
        if not profile.full_name and profile.first_name and profile.last_name:
            profile.full_name = f"{profile.first_name} {profile.last_name}"
        return profile
    
    def get_field(self, field_name):
        """Get a field value by name"""
        return getattr(self, field_name, "")


class ApplicationLogger:
    """Handles logging for the application"""
    
    def __init__(self, log_text_widget):
        self.log_text = log_text_widget
        self.logs = []
    
    def log(self, message, level="INFO"):
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] [{level}] {message}"
        self.logs.append(log_entry)
        
        # Update UI
        self.log_text.insert("end", log_entry + "\n")
        self.log_text.see("end")
        
        # Also save to file
        self._save_to_file(log_entry)
    
    def _save_to_file(self, entry):
        """Save log entry to file"""
        try:
            LOGS_DIR.mkdir(exist_ok=True)
            log_file = LOGS_DIR / f"application_{datetime.date.today()}.log"
            with open(log_file, "a", encoding="utf-8") as f:
                f.write(entry + "\n")
        except Exception as e:
            print(f"Failed to save log: {e}")
    
    def clear(self):
        self.logs = []
        self.log_text.delete("1.0", "end")


class JobApplicationAgent:
    """Main automation agent for filling job applications"""
    
    def __init__(self, profile, logger):
        self.profile = profile
        self.logger = logger
        self.playwright = None
        self.browser = None
        self.page = None
        self.is_running = False
        self.filled_fields = []
    
    def start(self, url):
        """Start the automation process"""
        self.is_running = True
        self.logger.log(f"Starting automation for: {url}")
        
        try:
            self.playwright = sync_playwright().start()
            self.browser = self.playwright.chromium.launch(headless=False)
            self.page = self.browser.new_page()
            
            self.logger.log("Browser launched successfully")
            
            # Navigate to URL
            self.logger.log(f"Navigating to {url}...")
            self.page.goto(url, wait_until="networkidle", timeout=60000)
            self.logger.log("Page loaded successfully")
            
            # Wait for page to settle
            time.sleep(2)
            
            # Fill the form
            self._fill_form()
            
            self.logger.log("Form filling completed!", "SUCCESS")
            self.is_running = False
            return True
            
        except Exception as e:
            self.logger.log(f"Error: {str(e)}", "ERROR")
            self.is_running = False
            return False
        finally:
            self.cleanup()
    
    def stop(self):
        """Stop the automation"""
        self.is_running = False
        self.logger.log("Stopping automation...")
        self.cleanup()
    
    def cleanup(self):
        """Clean up browser resources"""
        try:
            if self.page:
                self.page.close()
            if self.browser:
                self.browser.close()
            if self.playwright:
                self.playwright.stop()
            self.logger.log("Browser closed")
        except Exception as e:
            self.logger.log(f"Cleanup error: {str(e)}", "WARNING")
    
    def _fill_form(self):
        """Fill the job application form"""
        self.logger.log("Analyzing form fields...")
        
        # Get all form elements
        form_elements = self._detect_form_fields()
        self.logger.log(f"Found {len(form_elements)} form elements")
        
        filled_count = 0
        
        for element in form_elements:
            if not self.is_running:
                break
            
            try:
                field_label = element.get("label", "").lower()
                field_type = element.get("type", "")
                field_name = element.get("name", "")
                selector = element.get("selector")
                
                # Map field to profile data
                mapped_field = self._map_field(field_label, field_name)
                
                if mapped_field:
                    value = self.profile.get_field(mapped_field)
                    if value:
                        self._fill_field(selector, field_type, value)
                        self.filled_fields.append(field_label)
                        filled_count += 1
                        self.logger.log(f"Filled: {field_label} = {value[:20]}...")
                else:
                    self.logger.log(f"Skipped: {field_label} (no mapping)", "WARNING")
                    
            except Exception as e:
                self.logger.log(f"Error filling {field_label}: {str(e)}", "WARNING")
        
        self.logger.log(f"Successfully filled {filled_count} fields", "SUCCESS")
    
    def _detect_form_fields(self):
        """Detect all fillable form fields on the page"""
        fields = []
        
        # Text inputs
        text_inputs = self.page.query_selector_all("input[type='text'], input[type='email'], input[type='tel'], input[type='url'], input:not([type])")
        for inp in text_inputs:
            try:
                label = self._get_field_label(inp)
                name = inp.get_attribute("name") or ""
                id_attr = inp.get_attribute("id") or ""
                placeholder = inp.get_attribute("placeholder") or ""
                
                fields.append({
                    "type": "text",
                    "label": f"{label} {placeholder}".strip(),
                    "name": name,
                    "id": id_attr,
                    "selector": inp
                })
            except:
                pass
        
        # Email inputs
        email_inputs = self.page.query_selector_all("input[type='email']")
        for inp in text_inputs:
            if inp not in [f.get("selector") for f in fields if f.get("type") == "text"]:
                try:
                    label = self._get_field_label(inp)
                    fields.append({
                        "type": "email",
                        "label": label,
                        "name": inp.get_attribute("name") or "",
                        "selector": inp
                    })
                except:
                    pass
        
        # Textareas
        textareas = self.page.query_selector_all("textarea")
        for ta in textareas:
            try:
                label = self._get_field_label(ta)
                fields.append({
                    "type": "textarea",
                    "label": label,
                    "name": ta.get_attribute("name") or "",
                    "selector": ta
                })
            except:
                pass
        
        # Select dropdowns
        selects = self.page.query_selector_all("select")
        for sel in selects:
            try:
                label = self._get_field_label(sel)
                fields.append({
                    "type": "select",
                    "label": label,
                    "name": sel.get_attribute("name") or "",
                    "selector": sel
                })
            except:
                pass
        
        return fields
    
    def _get_field_label(self, element):
        """Get the label for a form element"""
        try:
            # Try to find associated label
            element_id = element.get_attribute("id")
            if element_id:
                label = self.page.query_selector(f"label[for='{element_id}']")
                if label:
                    return label.inner_text()
            
            # Try parent label
            parent = element.query_selector("xpath=..")
            if parent and parent.tag_name == "label":
                return parent.inner_text()
            
            # Try preceding sibling
            prev = element.evaluate("el => el.previousElementSibling")
            if prev and prev.tag_name in ["label", "span", "div"]:
                return prev.inner_text()
            
            # Try label in same container
            container = element.query_selector("xpath=../..")
            if container:
                labels = container.query_selector_all("label, span, .label, .field-label")
                if labels:
                    return labels[0].inner_text()
            
            return element.get_attribute("placeholder") or element.get_attribute("name") or ""
        except:
            return ""
    
    def _map_field(self, label, field_name):
        """Map a form field label to profile field"""
        label = label.lower()
        field_name = field_name.lower()
        
        # Check field mappings
        for keyword, profile_field in FIELD_MAPPINGS.items():
            if keyword in label or keyword in field_name:
                return profile_field
        
        # Additional pattern matching
        patterns = {
            r"\bfirst\b.*\bname\b": "first_name",
            r"\blast\b.*\bname\b": "last_name",
            r"\bemail\b": "email",
            r"\bphone\b|\btel\b|\bmobile\b": "phone",
            r"\baddress\b": "address",
            r"\bcity\b": "city",
            r"\bstate\b|\bprovince\b": "state",
            r"\bzip\b|\bpostal\b": "zip_code",
            r"\bcountry\b": "country",
            r"\blinkedin\b": "linkedin_url",
            r"\bgithub\b": "github_url",
            r"\bportfolio\b|\bwebsite\b": "portfolio_url",
            r"\bcompany\b|\ademployer\b": "company",
            r"\btitle\b|\bposition\b|\brole\b": "job_title",
            r"\beducation\b|\buniversity\b|\bcollege\b": "education",
            r"\bdegree\b": "degree",
            r"\bskills\b": "skills",
            r"\bresume\b|\bcv\b": "resume",
        }
        
        for pattern, field in patterns.items():
            if re.search(pattern, label):
                return field
        
        return None
    
    def _fill_field(self, selector, field_type, value):
        """Fill a specific field based on its type"""
        try:
            if field_type in ["text", "email", "tel", "url"]:
                selector.fill(value)
            elif field_type == "textarea":
                selector.fill(value)
            elif field_type == "select":
                # Try to select by value or text
                try:
                    selector.select_option(value)
                except:
                    # Try finding option by text
                    options = selector.query_selector_all("option")
                    for opt in options:
                        if value.lower() in opt.inner_text().lower():
                            opt.click()
                            break
            elif field_type == "checkbox":
                if value.lower() in ["true", "yes", "1", "checked"]:
                    if not selector.is_checked():
                        selector.check()
        except Exception as e:
            raise Exception(f"Failed to fill field: {str(e)}")


class ProfileManager:
    """Manages candidate profiles"""
    
    def __init__(self, profiles_dir=PROFILES_DIR):
        self.profiles_dir = profiles_dir
        self.profiles_dir.mkdir(exist_ok=True)
    
    def get_profiles(self):
        """Get all available profiles"""
        profiles = {}
        for file in self.profiles_dir.glob("*.json"):
            try:
                with open(file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    name = file.stem
                    profiles[name] = data
            except Exception as e:
                print(f"Error loading profile {file}: {e}")
        return profiles
    
    def save_profile(self, name, profile_data):
        """Save a profile"""
        file_path = self.profiles_dir / f"{name}.json"
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(profile_data, f, indent=4)
    
    def delete_profile(self, name):
        """Delete a profile"""
        file_path = self.profiles_dir / f"{name}.json"
        if file_path.exists():
            file_path.unlink()
    
    def load_profile(self, name):
        """Load a specific profile"""
        file_path = self.profiles_dir / f"{name}.json"
        if file_path.exists():
            with open(file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        return None


class JobApplicationGUI(ctk.CTk):
    """Main GUI for the Job Application Agent"""
    
    def __init__(self):
        super().__init__()
        
        self.title(APP_TITLE)
        self.geometry("900x700")
        self.resizable(True, True)
        
        # Configure grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)
        
        # Initialize managers
        self.profile_manager = ProfileManager()
        self.profiles = self.profile_manager.get_profiles()
        self.current_agent = None
        self.is_running = False
        
        # Create default profile if none exists
        if not self.profiles:
            self._create_default_profile()
            self.profiles = self.profile_manager.get_profiles()
        
        # Build UI
        self._build_header()
        self._build_input_section()
        self._build_control_section()
        self._build_log_section()
        self._build_history_section()
        
        # Set background color
        self.configure(fg_color=COLORS["background"])
    
    def _create_default_profile(self):
        """Create a default profile template"""
        default_profile = CandidateProfile()
        default_profile.first_name = "John"
        default_profile.last_name = "Doe"
        default_profile.full_name = "John Doe"
        default_profile.email = "john.doe@email.com"
        default_profile.phone = "(555) 123-4567"
        default_profile.address = "123 Main Street"
        default_profile.city = "New York"
        default_profile.state = "NY"
        default_profile.zip_code = "10001"
        default_profile.country = "United States"
        default_profile.linkedin_url = "https://linkedin.com/in/johndoe"
        default_profile.github_url = "https://github.com/johndoe"
        default_profile.portfolio_url = "https://johndoe.com"
        
        self.profile_manager.save_profile("default", default_profile.to_dict())
    
    def _build_header(self):
        """Build the header section"""
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="ew")
        
        self.title_label = ctk.CTkLabel(
            self.header_frame,
            text="🤖 AutoFill AI - Job Application Agent",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=COLORS["accent"]
        )
        self.title_label.pack(side="left")
        
        self.version_label = ctk.CTkLabel(
            self.header_frame,
            text=f"v{APP_VERSION}",
            font=ctk.CTkFont(size=12),
            text_color=COLORS["text_secondary"]
        )
        self.version_label.pack(side="right")
    
    def _build_input_section(self):
        """Build the input section"""
        self.input_frame = ctk.CTkFrame(self, fg_color=COLORS["secondary"])
        self.input_frame.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        
        # Job URL input
        self.url_label = ctk.CTkLabel(
            self.input_frame,
            text="Job Application URL:",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=COLORS["text"]
        )
        self.url_label.grid(row=0, column=0, padx=10, pady=(10, 5), sticky="w")
        
        self.url_entry = ctk.CTkEntry(
            self.input_frame,
            placeholder_text="Paste job application URL here (e.g., https://careers.company.com/apply/...)",
            height=40,
            font=ctk.CTkFont(size=13)
        )
        self.url_entry.grid(row=1, column=0, padx=10, pady=(0, 10), sticky="ew")
        
        # Profile selection
        self.profile_label = ctk.CTkLabel(
            self.input_frame,
            text="Select Candidate Profile:",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=COLORS["text"]
        )
        self.profile_label.grid(row=2, column=0, padx=10, pady=(10, 5), sticky="w")
        
        self.profile_combo = ctk.CTkComboBox(
            self.input_frame,
            values=list(self.profiles.keys()),
            height=40,
            font=ctk.CTkFont(size=13),
            command=self._on_profile_select
        )
        self.profile_combo.grid(row=3, column=0, padx=10, pady=(0, 10), sticky="ew")
        
        # Profile buttons
        self.profile_buttons_frame = ctk.CTkFrame(self.input_frame, fg_color="transparent")
        self.profile_buttons_frame.grid(row=4, column=0, padx=10, pady=(0, 10), sticky="ew")
        
        self.edit_profile_btn = ctk.CTkButton(
            self.profile_buttons_frame,
            text="✏️ Edit Profile",
            command=self._edit_profile,
            fg_color=COLORS["primary"],
            hover_color="#2A4A6F"
        )
        self.edit_profile_btn.pack(side="left", padx=(0, 10))
        
        self.new_profile_btn = ctk.CTkButton(
            self.profile_buttons_frame,
            text="➕ New Profile",
            command=self._new_profile,
            fg_color=COLORS["primary"],
            hover_color="#2A4A6F"
        )
        self.new_profile_btn.pack(side="left", padx=(0, 10))
        
        self.delete_profile_btn = ctk.CTkButton(
            self.profile_buttons_frame,
            text="🗑️ Delete Profile",
            command=self._delete_profile,
            fg_color=COLORS["error"],
            hover_color="#C0392B"
        )
        self.delete_profile_btn.pack(side="left")
        
        self.input_frame.grid_columnconfigure(0, weight=1)
    
    def _build_control_section(self):
        """Build the control buttons section"""
        self.control_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.control_frame.grid(row=2, column=0, padx=20, pady=10, sticky="ew")
        
        self.start_btn = ctk.CTkButton(
            self.control_frame,
            text="🚀 Start Automation",
            command=self._start_automation,
            fg_color=COLORS["success"],
            hover_color="#27AE60",
            height=50,
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.start_btn.pack(side="left", padx=(0, 10), fill="x", expand=True)
        
        self.stop_btn = ctk.CTkButton(
            self.control_frame,
            text="⏹️ Stop",
            command=self._stop_automation,
            fg_color=COLORS["error"],
            hover_color="#C0392B",
            height=50,
            font=ctk.CTkFont(size=16, weight="bold"),
            state="disabled"
        )
        self.stop_btn.pack(side="left", fill="x", expand=True)
        
        self.clear_log_btn = ctk.CTkButton(
            self.control_frame,
            text="🧹 Clear Log",
            command=self._clear_log,
            fg_color=COLORS["warning"],
            hover_color="#D68910",
            height=50,
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.clear_log_btn.pack(side="left", padx=(10, 0), fill="x", expand=True)
    
    def _build_log_section(self):
        """Build the log display section"""
        self.log_frame = ctk.CTkFrame(self, fg_color=COLORS["secondary"])
        self.log_frame.grid(row=3, column=0, padx=20, pady=10, sticky="nsew")
        
        self.log_label = ctk.CTkLabel(
            self.log_frame,
            text="📋 Activity Log",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=COLORS["text"]
        )
        self.log_label.pack(pady=(10, 5), padx=10, anchor="w")
        
        self.log_text = ctk.CTkTextbox(
            self.log_frame,
            font=ctk.CTkFont(size=12),
            wrap="word"
        )
        self.log_text.pack(pady=(0, 10), padx=10, fill="both", expand=True)
        
        # Initialize logger
        self.logger = ApplicationLogger(self.log_text)
        self.logger.log("Application started. Please enter a job URL and select a profile.")
    
    def _build_history_section(self):
        """Build the history section"""
        self.history_frame = ctk.CTkFrame(self, fg_color=COLORS["secondary"])
        self.history_frame.grid(row=4, column=0, padx=20, pady=(0, 20), sticky="ew")
        
        self.history_label = ctk.CTkLabel(
            self.history_frame,
            text="📜 Application History",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=COLORS["text"]
        )
        self.history_label.pack(pady=(10, 5), padx=10, anchor="w")
        
        self.history_text = ctk.CTkTextbox(
            self.history_frame,
            height=80,
            font=ctk.CTkFont(size=11)
        )
        self.history_text.pack(pady=(0, 10), padx=10, fill="x")
        
        self._load_history()
    
    def _load_history(self):
        """Load application history"""
        try:
            LOGS_DIR.mkdir(exist_ok=True)
            history_file = LOGS_DIR / "history.json"
            if history_file.exists():
                with open(history_file, "r") as f:
                    history = json.load(f)
                    for entry in history[-10:]:  # Last 10 entries
                        self.history_text.insert("end", f"{entry['timestamp']} - {entry['url']} - {entry['status']}\n")
        except Exception as e:
            print(f"Error loading history: {e}")
    
    def _save_history(self, url, status):
        """Save to application history"""
        try:
            history_file = LOGS_DIR / "history.json"
            history = []
            if history_file.exists():
                with open(history_file, "r") as f:
                    history = json.load(f)
            
            history.append({
                "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "url": url,
                "status": status
            })
            
            # Keep only last 50 entries
            history = history[-50:]
            
            with open(history_file, "w") as f:
                json.dump(history, f, indent=2)
        except Exception as e:
            print(f"Error saving history: {e}")
    
    def _on_profile_select(self, selection):
        """Handle profile selection"""
        self.logger.log(f"Selected profile: {selection}")
    
    def _edit_profile(self):
        """Open profile editor"""
        profile_name = self.profile_combo.get()
        profile_data = self.profile_manager.load_profile(profile_name)
        
        if profile_data:
            self._open_profile_editor(profile_name, profile_data)
    
    def _new_profile(self):
        """Create a new profile"""
        self._open_profile_editor("new", CandidateProfile().to_dict())
    
    def _delete_profile(self):
        """Delete selected profile"""
        profile_name = self.profile_combo.get()
        
        if profile_name == "default":
            messagebox.showwarning("Cannot Delete", "Cannot delete the default profile.")
            return
        
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete the profile '{profile_name}'?"):
            self.profile_manager.delete_profile(profile_name)
            self.profiles = self.profile_manager.get_profiles()
            self.profile_combo.configure(values=list(self.profiles.keys()))
            self.logger.log(f"Deleted profile: {profile_name}")
    
    def _open_profile_editor(self, profile_name, profile_data):
        """Open profile editor window"""
        editor = ProfileEditor(self, profile_name, profile_data, self.profile_manager)
        editor.grab_set()
        
        # Wait for editor to close
        self.wait_window(editor)
        
        # Refresh profiles
        self.profiles = self.profile_manager.get_profiles()
        self.profile_combo.configure(values=list(self.profiles.keys()))
    
    def _start_automation(self):
        """Start the job application automation"""
        url = self.url_entry.get().strip()
        profile_name = self.profile_combo.get()
        
        if not url:
            messagebox.showwarning("Missing URL", "Please enter a job application URL.")
            return
        
        if not url.startswith(("http://", "https://")):
            messagebox.showwarning("Invalid URL", "Please enter a valid URL starting with http:// or https://")
            return
        
        # Load profile
        profile_dict = self.profile_manager.load_profile(profile_name)
        if not profile_dict:
            messagebox.showerror("Error", "Could not load profile.")
            return
        
        profile = CandidateProfile.from_dict(profile_dict)
        
        # Update UI state
        self.is_running = True
        self.start_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        self.url_entry.configure(state="disabled")
        
        # Create and start agent
        self.current_agent = JobApplicationAgent(profile, self.logger)
        
        # Run in separate thread
        thread = threading.Thread(target=self._run_automation, args=(url,))
        thread.daemon = True
        thread.start()
    
    def _run_automation(self, url):
        """Run automation in separate thread"""
        try:
            success = self.current_agent.start(url)
            
            if success:
                self._save_history(url, "SUCCESS")
                self.logger.log("Automation completed successfully!", "SUCCESS")
                messagebox.showinfo("Success", "Job application form filled successfully!")
            else:
                self._save_history(url, "FAILED")
                self.logger.log("Automation failed. Check logs for details.", "ERROR")
                messagebox.showerror("Failed", "Failed to complete automation. Check logs for details.")
        except Exception as e:
            self.logger.log(f"Error: {str(e)}", "ERROR")
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
        finally:
            # Reset UI state
            self.after(0, self._reset_ui)
    
    def _stop_automation(self):
        """Stop the automation"""
        if self.current_agent:
            self.current_agent.stop()
        self._reset_ui()
        self.logger.log("Automation stopped by user", "WARNING")
    
    def _reset_ui(self):
        """Reset UI to default state"""
        self.is_running = False
        self.start_btn.configure(state="normal")
        self.stop_btn.configure(state="disabled")
        self.url_entry.configure(state="normal")
        self.current_agent = None
    
    def _clear_log(self):
        """Clear the log display"""
        self.logger.clear()


class ProfileEditor(ctk.CTkToplevel):
    """Profile editor window"""
    
    def __init__(self, parent, profile_name, profile_data, profile_manager):
        super().__init__(parent)
        
        self.profile_name = profile_name
        self.profile_data = profile_data
        self.profile_manager = profile_manager
        
        self.title("Edit Profile" if profile_name != "new" else "New Profile")
        self.geometry("600x700")
        self.resizable(True, True)
        
        self.configure(fg_color=COLORS["background"])
        
        self._build_ui()
        
        # Load profile data
        self._load_data()
    
    def _build_ui(self):
        """Build the profile editor UI"""
        self.scroll_frame = ctk.CTkScrollableFrame(
            self,
            label_text="Profile Details",
            label_font=ctk.CTkFont(size=16, weight="bold")
        )
        self.scroll_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Fields configuration
        fields = [
            ("first_name", "First Name"),
            ("last_name", "Last Name"),
            ("full_name", "Full Name"),
            ("email", "Email Address"),
            ("phone", "Phone Number"),
            ("address", "Street Address"),
            ("city", "City"),
            ("state", "State/Province"),
            ("zip_code", "ZIP/Postal Code"),
            ("country", "Country"),
            ("linkedin_url", "LinkedIn URL"),
            ("github_url", "GitHub URL"),
            ("portfolio_url", "Portfolio Website"),
            ("company", "Current Company"),
            ("job_title", "Job Title"),
            ("work_experience", "Work Experience (years)"),
            ("education", "Education/University"),
            ("degree", "Degree"),
            ("field_of_study", "Field of Study"),
            ("skills", "Skills (comma separated)"),
            ("resume", "Resume File Path"),
            ("cover_letter", "Cover Letter"),
            ("notes", "Additional Notes"),
        ]
        
        self.entries = {}
        
        for field_key, field_label in fields:
            label = ctk.CTkLabel(
                self.scroll_frame,
                text=field_label,
                font=ctk.CTkFont(size=13, weight="bold")
            )
            label.pack(pady=(10, 0), anchor="w")
            
            if field_key in ["resume"]:
                # File path with browse button
                frame = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
                frame.pack(fill="x", pady=2)
                
                entry = ctk.CTkEntry(frame, placeholder_text=f"Enter {field_label.lower()}")
                entry.pack(side="left", fill="x", expand=True, padx=(0, 5))
                
                browse_btn = ctk.CTkButton(
                    frame,
                    text="Browse",
                    width=80,
                    command=lambda e=entry: self._browse_file(e)
                )
                browse_btn.pack(side="right")
            else:
                entry = ctk.CTkEntry(
                    self.scroll_frame,
                    placeholder_text=f"Enter {field_label.lower()}"
                )
                entry.pack(pady=2, fill="x")
            
            self.entries[field_key] = entry
        
        # Buttons
        button_frame = ctk.CTkFrame(self, fg_color="transparent")
        button_frame.pack(pady=20)
        
        save_btn = ctk.CTkButton(
            button_frame,
            text="💾 Save Profile",
            command=self._save,
            fg_color=COLORS["success"],
            hover_color="#27AE60",
            height=40,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        save_btn.pack(side="left", padx=10)
        
        cancel_btn = ctk.CTkButton(
            button_frame,
            text="Cancel",
            command=self.destroy,
            fg_color=COLORS["error"],
            hover_color="#C0392B",
            height=40
        )
        cancel_btn.pack(side="left", padx=10)
    
    def _load_data(self):
        """Load profile data into entries"""
        for key, entry in self.entries.items():
            if key in self.profile_data:
                entry.insert(0, self.profile_data[key])
    
    def _browse_file(self, entry_widget):
        """Browse for file"""
        file_path = filedialog.askopenfilename(
            title="Select File",
            filetypes=[
                ("All Files", "*.*"),
                ("PDF Files", "*.pdf"),
                ("Word Documents", "*.doc *.docx"),
                ("Text Files", "*.txt")
            ]
        )
        if file_path:
            entry_widget.delete(0, "end")
            entry_widget.insert(0, file_path)
    
    def _save(self):
        """Save the profile"""
        # Get new profile name if creating new
        profile_name = self.profile_name
        
        if profile_name == "new":
            # Ask for profile name
            dialog = ctk.CTkInputDialog(title="Profile Name", text="Enter a name for this profile:")
            profile_name = dialog.get_input()
            
            if not profile_name:
                return
            
            if profile_name in self.profile_manager.get_profiles():
                messagebox.showerror("Error", "A profile with this name already exists.")
                return
        
        # Collect data
        profile_dict = {}
        for key, entry in self.entries.items():
            profile_dict[key] = entry.get()
        
        # Save
        self.profile_manager.save_profile(profile_name, profile_dict)
        
        messagebox.showinfo("Success", f"Profile '{profile_name}' saved successfully!")
        self.destroy()


def main():
    """Main entry point"""
    # Create required directories
    PROFILES_DIR.mkdir(exist_ok=True)
    LOGS_DIR.mkdir(exist_ok=True)
    SCREENSHOTS_DIR.mkdir(exist_ok=True)
    
    # Launch GUI
    app = JobApplicationGUI()
    app.mainloop()


if __name__ == "__main__":
    main()

