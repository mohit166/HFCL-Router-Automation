# 🚀 HFCL Router Automation Portal

A full-stack Flask-based Network Automation Portal designed to automate the generation, management, and synchronization of HFCL router configurations.

Built for Network Engineers and NOC teams to eliminate manual configuration generation and streamline deployment workflows.

---

## 📌 Project Overview

HFCL Router Automation Portal is a web-based automation platform that generates router configurations from user inputs or Excel bulk uploads.

The application supports:

- Single Router Configuration Generation
- Bulk Router Configuration Generation
- Automatic Configuration History
- Activity Logs
- Configuration Backup
- Manual File Synchronization to Remote File Server
- Docker Deployment
- AWS Deployment
- Health Monitoring
- Dark Mode UI

The primary objective is to reduce manual configuration effort and improve operational efficiency inside a Network Operations Center (NOC).

---

# ✨ Features

## 🔹 Authentication

- Secure Login
- Session Management
- Protected Routes

---

## 🔹 Dashboard

Displays:

- Successful Jobs
- Failed Jobs
- Total Configurations Generated
- Bulk Upload Statistics
- Recent Activity
- Charts & Analytics

---

## 🔹 Single Router Generator

Generate router configurations using a web form.

Features:

- Automatic Router-ID Calculation
- Loopback Generation
- RD Calculation
- NET-ID Calculation
- Jinja2 Template Rendering

---

## 🔹 Bulk Configuration Generator

Upload Excel Sheet →

Generate hundreds of configurations automatically.

Supported:

- XLSX
- Bulk Processing
- Error Handling

---

## 🔹 Generated Files

Manage generated configurations.

Features:

- Search
- View
- Download
- Delete
- Sync to File Server

---

## 🔹 Manual File Synchronization

Configurations are generated **independently** of the file server.

Whenever the file server becomes available:

- Sync individual files
- Track synchronization status

Status:

🟢 Synced

🟡 Pending

---

## 🔹 Configuration History

Maintains complete history including:

- Timestamp
- Username
- Router Name
- Job Type
- Configuration Status
- Synchronization Status

---

## 🔹 Activity Logs

Records every important operation including:

- Login
- Config Generation
- Sync
- Delete
- Backup

---

## 🔹 Backup

Download complete application backup as ZIP.

Includes:

- Output Configurations
- Uploads
- Logs
- History

---

## 🔹 Health Check

REST endpoint:

```
/health
```

Returns

```json
{
  "status":"UP",
  "application":"HFCL Router Automation",
  "version":"1.0"
}
```

---

## 🔹 Dark Mode

One-click Dark/Light theme switching.

---

## 🔹 Loading Spinner

Modern loading animation during long-running operations.

---

# 🐳 Docker Support

Application is fully containerized.

Components:

- Flask
- Gunicorn
- Nginx
- Docker Compose

---

# ☁ AWS Deployment

Successfully deployed on AWS EC2.

Supports:

- Public Access
- Nginx Reverse Proxy
- Docker Compose Deployment

---

# 🛠 Tech Stack

### Backend

- Python
- Flask
- Jinja2

### Frontend

- HTML
- CSS
- Bootstrap
- JavaScript

### Automation

- Jinja2 Templates
- Shell Scripts
- SCP
- SSH

### DevOps

- Docker
- Docker Compose
- Gunicorn
- Nginx

### Deployment

- AWS EC2

---

# 📂 Project Structure

```
HFCL-Router-Automation
│
├── app.py
├── calculator.py
├── generator.py
├── bulk_generator.py
├── history.py
├── sync.py
├── logger.py
├── backup.py
│
├── templates/
├── static/
├── output/
├── uploads/
├── history/
├── logs/
│
├── Dockerfile
├── docker-compose.yml
├── gunicorn.conf.py
│
└── requirements.txt
```

---

# ⚙ Installation

Clone repository

```bash
git clone https://github.com/YOUR_USERNAME/HFCL-Router-Automation.git

cd HFCL-Router-Automation
```

Create virtual environment

```bash
python3 -m venv venv
```

Activate

Linux

```bash
source venv/bin/activate
```

Windows

```bash
venv\Scripts\activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

Run

```bash
python app.py
```

---

# 🐳 Docker

Build

```bash
docker compose build
```

Run

```bash
docker compose up -d
```

Application:

```
http://localhost
```

---

# 📊 Current Workflow

```
Excel Upload
      │
      ▼
Generate Configurations
      │
      ▼
Save in Output Folder
      │
      ▼
Write History
      │
      ▼
Sync Status = Pending
      │
      ▼
Manual Sync
      │
      ▼
Remote File Server
      │
      ▼
Status = Synced
```

---

# 📈 Future Enhancements

- Sync All Pending Configurations
- Automatic Background Sync
- SQLite/PostgreSQL Database
- Role Based Access Control
- REST APIs
- Configuration Diff Viewer
- SSH Push to Routers
- Email Notifications
- Audit Reports

---

# 📷 Screenshots

Dashboard

*(Add Screenshot)*

Generated Files

*(Add Screenshot)*

Bulk Upload

*(Add Screenshot)*

History

*(Add Screenshot)*

---

# 👨‍💻 Author

**Mohit Sharma**

Network Engineer | Python Automation | Linux | Docker | AWS

GitHub:

https://github.com/mohit166





---

# ⭐ If you like this project

Please consider giving it a ⭐ on GitHub.
