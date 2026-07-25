from sync import sync_file
from history import update_sync_status
from logger import write_log
import os
import subprocess
from pathlib import Path
from datetime import datetime
from collections import Counter
from auth import login_required, roles_required

from dotenv import load_dotenv
import os

import os
from datetime import datetime
from flask import jsonify
import pandas as pd
from werkzeug.utils import secure_filename

from flask import (
    Flask,
    render_template,
    request,
    send_from_directory,
    redirect,
    url_for,
    session
)

from backup import create_backup
from history import (
    write_history,
    read_history,
    update_sync_status,
    get_sync_status
)

from users import USERS
from calculator import calculate_router_values
from generator import ConfigGenerator
load_dotenv()

from sync import is_server_reachable

print(is_server_reachable())

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")

UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER")
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs("output", exist_ok=True)

generator = ConfigGenerator()

FILE_SERVER = "terauser@172.16.129.51:/home/terauser/ROUTER-CONFIG/"

@app.context_processor
def inject_user():

    return {
        "current_user": session.get("user"),
        "current_role": session.get("role")
    }
#----------------------------------
#LOGIN
#--------------------------------

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        print("=" * 50)
        print("Username:", repr(username))
        print("Password:", repr(password))
        print("USERS:", USERS)
        print("User exists:", username in USERS)

        if username in USERS:
            print("Stored password:", repr(USERS[username]["password"]))

        if (
            username in USERS
            and USERS[username]["password"] == password
        ):

            print("LOGIN SUCCESS")

            session["user"] = username
            session["role"] = USERS[username]["role"]

            return redirect(url_for("dashboard"))

        print("LOGIN FAILED")

        return render_template(
            "login.html",
            error="Invalid username or password."
        )

    return render_template("login.html")
#----------------------------------
#LOGOUT
#--------------------------------

@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))


#----------------------------------
#DASHBOARD
#--------------------------------
@app.route("/dashboard")
@login_required
def dashboard():

    # ---------------- History Statistics ----------------

    records = read_history()

    success = 0
    failed = 0

    daily = {}
    users = {}

    bulk_count = 0

    for row in records:

        if row["Config_Status"] == "SUCCESS":
            success += 1
        else:
            failed += 1

        if row["Type"] == "Bulk":
            bulk_count += 1

        date = row["Timestamp"].split()[0]
        daily[date] = daily.get(date, 0) + 1

        username = row["Username"]
        users[username] = users.get(username, 0) + 1

    # ---------------- Recent Logs ----------------

    recent_logs = []

    log_file = Path("logs/router_generator.log")

    if log_file.exists():

        with open(log_file) as f:
            recent_logs = f.readlines()[-10:]

        recent_logs.reverse()

    # ---------------- File Statistics ----------------

    files_count = len(list(Path("output").glob("*.cfg")))

    output_exists = Path("output").exists()

    upload_exists = Path("uploads").exists()

    # ---------------- Dashboard ----------------

    dashboard = {
    "success": success,
    "failed": failed,
    "configs": files_count,
    "bulk_jobs": bulk_count
    }

    return render_template(
    "dashboard.html",

    dashboard=dashboard,

    success=success,
    failed=failed,

    files_count=files_count,
    bulk_count=bulk_count,

    output_exists=output_exists,
    upload_exists=upload_exists,

    recent_logs=recent_logs,

    daily_labels=list(daily.keys()),
    daily_values=list(daily.values()),

    user_labels=list(users.keys()),
    user_values=list(users.values())
)

@app.route("/")
def home():

    if "user" not in session:
        return redirect(url_for("login"))

    return redirect(url_for("dashboard"))

# ---------------------------------------------------------
# SINGLE ROUTER
# ---------------------------------------------------------

@app.route("/single", methods=["GET", "POST"])
@roles_required("Administrator", "Engineer")
def index():

    if request.method == "POST":

        hostname = request.form["hostname"]
        management_ip = request.form["management_ip"]
        loopback = request.form["loopback"]
        neighbor_count = request.form.get("neighbor_count","2")

        if neighbor_count == "1":
            neighbor2 = ""
            p2p_desc2 = ""
            p2p_ip2 = ""

        neighbor1 = request.form["neighbor1"]
        neighbor2 = request.form["neighbor2"]

        p2p_desc1 = request.form["p2p_desc1"]
        p2p_desc2 = request.form["p2p_desc2"]

        p2p_ip1 = request.form["p2p_ip1"]
        p2p_ip2 = request.form["p2p_ip2"]

        rack_name = request.form["rack_name"]
        rack_ip = request.form["rack_ip"]

        try:
            calculated = calculate_router_values(loopback)

        except ValueError as e:

            write_log(
                "FAILED",
                hostname,
                str(e)
             )

            write_history(
                session["user"],
                session["role"],
                hostname,
                "Single",
                "FAILED",
                "-",
                "-"
            )

            return render_template(
                "index.html",
                error=str(e),
                form=request.form
            )

        router_data = {

            "hostname": hostname,
            "management_ip": management_ip,
            "loopback": loopback,

            "neighbor_count": neighbor_count,
            "neighbor1": neighbor1,
            "neighbor2": neighbor2,

            "p2p_desc1": p2p_desc1,
            "p2p_desc2": p2p_desc2,

            "p2p_ip1": p2p_ip1,
            "p2p_ip2": p2p_ip2,

            "rack_name": rack_name,
            "rack_ip": rack_ip,

            **calculated

        }

        output_file = f"output/{hostname}.cfg"

        generator.generate(
        router_data,
        output_file
        )

        
        write_log(
            "SUCCESS",
            hostname,
            "Configuration generated and uploaded."
        )

        write_history(
            session["user"],
            session["role"],
            hostname,
            "Single",
            "SUCCESS",      # Configuration Status
            "PENDING",      # Sync Status
            f"{hostname}.cfg"
        )

        return render_template(
            "success.html",
            hostname=hostname,
            router_id=router_data["router_id"],
            net_id=router_data["net_id"],
            rd=router_data["rd"],
            output_file=output_file,
            filename=f"{hostname}.cfg"
        )

    return render_template("index.html")


# ---------------------------------------------------------
# DOWNLOAD
# ---------------------------------------------------------

@app.route("/download/<filename>")
def download(filename):

    return send_from_directory(
        "output",
        filename,
        as_attachment=True
    )

@app.route("/delete/<filename>")
@login_required
def delete_file(filename):

    filepath = os.path.join("output", filename)

    if os.path.exists(filepath):

        os.remove(filepath)

        write_log(
            "SUCCESS",
            filename,
            "Configuration deleted."
        )

        write_history(
            session["user"],
            session["role"],
            filename.replace(".cfg", ""),
            "Delete",
            "SUCCESS",
            "-",
            "-"
        )

    return redirect(url_for("generated_files"))

# ---------------------------------------------------------
# VIEW CONFIGURATION
# ---------------------------------------------------------

@app.route("/view/<filename>")
@login_required
def view_file(filename):

    filepath = os.path.join("output", filename)

    if not os.path.exists(filepath):
        return "File not found", 404

    with open(filepath, "r") as f:
        content = f.read()

    return render_template(
        "view_config.html",
        filename=filename,
        content=content
    )

# ---------------------------------------------------------
# ABOUT
# ---------------------------------------------------------

@app.route("/about")
@login_required
def about():

    return render_template("about.html")

# ---------------------------------------------------------
# GENERATED FILES
# ---------------------------------------------------------

@app.route("/files")
@login_required
def generated_files():

    output_dir = Path("output")

    files = []

    if output_dir.exists():

        for file in output_dir.glob("*.cfg"):

            files.append({

                "name": file.name,

                "size": round(file.stat().st_size / 1024, 2),

                "modified": datetime.fromtimestamp(
                    file.stat().st_mtime
                ).strftime("%d-%b-%Y %H:%M"),
                
                "sync_status": get_sync_status(file.name)

            })

    files.sort(
        key=lambda x: x["modified"],
        reverse=True
    )
    
    return render_template(
        "files.html",
        files=files
    )


# ---------------------------------------------------------
# BULK UPLOAD
# ---------------------------------------------------------

@app.route("/bulk", methods=["GET", "POST"])
@roles_required("Administrator", "Engineer")
def bulk_upload():


    if request.method == "POST":

        if "excel_file" not in request.files:
            return render_template(
                "bulk_upload.html",
                error="Please select an Excel file."
            )

        file = request.files["excel_file"]

        if file.filename == "":
            return render_template(
                "bulk_upload.html",
                error="Please select an Excel file."
            )

        filename = secure_filename(file.filename)

        filepath = os.path.join(
            app.config["UPLOAD_FOLDER"],
            filename
        )

        file.save(filepath)

        df = pd.read_excel(filepath)

        generated_files = []
        failed_files = []

        for _, row in df.iterrows():

            try:

                router_data = {

                    "hostname": row["hostname"],
                    "management_ip": row["management_ip"],
                    "loopback": row["loopback"],

                    "neighbor1": row["neighbor1"],
                    "neighbor2": row["neighbor2"],

                    "p2p_desc1": row["p2p_desc1"],
                    "p2p_desc2": row["p2p_desc2"],

                    "p2p_ip1": row["p2p_ip1"],
                    "p2p_ip2": row["p2p_ip2"],

                    "rack_name": row["rack_name"],
                    "rack_ip": row["rack_ip"]

                }


                # Convert Excel NaN values to empty strings
                for field in [
                    "neighbor2",
                    "p2p_desc2",
                    "p2p_ip2"
                ]:
                    if pd.isna(router_data[field]):
                        router_data[field] = ""
                    else:
                        router_data[field] = str(router_data[field]).strip()

                # Determine topology automatically
                if router_data["neighbor2"] == "":

                   router_data["neighbor_count"] = "1"

                   router_data["p2p_desc2"] = ""
                   router_data["p2p_ip2"] = ""

                else:

                   router_data["neighbor_count"] = "2"

                if router_data["neighbor_count"] == "1":

                    router_data["neighbor2"] = ""

                    router_data["p2p_desc2"] = ""

                    router_data["p2p_ip2"] = ""
                

                router_data.update(
                    calculate_router_values(
                        router_data["loopback"]
                    )
                )

                output_file = f"output/{router_data['hostname']}.cfg"

                generator.generate(
                    router_data,
                    output_file
                )

                generated_files.append(
                    router_data["hostname"]
                )

                write_log(
                    "SUCCESS",
                    router_data["hostname"],
                    "Bulk configuration generated."
                )

                write_history(
                    session["user"],
                    session["role"],
                    router_data["hostname"],
                    "Bulk",
                    "SUCCESS",
                    "PENDING",
                    f"{router_data['hostname']}.cfg"
                )

            except Exception as e:

                hostname = str(row.get("hostname", "UNKNOWN"))

                failed_files.append({
                    "hostname": hostname,
                    "reason": str(e)
                    })

                write_log(
                    "FAILED",
                    hostname,
                    str(e)
                
                )

                write_history(
                    session["user"],
                    session["role"],
                    hostname,
                    "Bulk",
                    "FAILED",
                    "-",
                    "-"
               )

        return render_template(
            "bulk_summary.html",
            filename=filename,
            total=len(generated_files),
            generated_files=generated_files,
            failed_files=failed_files
        )

    return render_template("bulk_upload.html")

# ---------------------------------------------------------
# LOGS
# ---------------------------------------------------------

@app.route("/logs")
@login_required
def logs():

    log_file = "logs/router_generator.log"

    log_entries = []

    if os.path.exists(log_file):

        with open(log_file) as f:
            log_entries = f.readlines()

        log_entries.reverse()

    return render_template(
        "logs.html",
        logs=log_entries
    )

# ---------------------------------------------------------
# HISTORY
# ---------------------------------------------------------

@app.route("/history")
@login_required
def history():

    records = read_history()
    
    success = 0
    failed = 0

    daily = {}
    users = {}

    for row in records:

        if row["Config_Status"] == "SUCCESS":
            success += 1
        else:
            failed += 1

        date = row["Timestamp"].split()[0]

        daily[date] = daily.get(date, 0) + 1

        user = row["Username"]

        users[user] = users.get(user, 0) + 1

   
    return render_template(
        "history.html",
        records=records,
    )

@app.route("/backup")
@login_required
def backup():

    filename = create_backup()

    return send_from_directory(
        "backup",
        filename,
        as_attachment=True
    )

@app.route("/health")
def health():

    checks = {}

    folders = [
        "output",
        "uploads",
        "history",
        "logs"
    ]

    for folder in folders:

        if os.path.exists(folder):
            checks[folder] = "OK"
        else:
            checks[folder] = "MISSING"

    overall = (
        "UP"
        if all(v == "OK" for v in checks.values())
        else "DEGRADED"
    )

    return jsonify({

        "status": overall,

        "application": "HFCL Router Automation",

        "version": "1.0",

        "timestamp": datetime.now().strftime("%d-%b-%Y %H:%M:%S"),

        "checks": checks

    })

@app.errorhandler(404)
def page_not_found(error):

    return render_template(
        "404.html"
    ), 404


@app.errorhandler(403)
def forbidden(error):

    return render_template(
        "403.html"
    ), 403


@app.errorhandler(500)
def internal(error):

    return render_template(
        "500.html"
    ), 500


#---------sync-------------
@app.route("/sync/<filename>")
@login_required
def sync(filename):

    print("=" * 60)
    print("SYNC ROUTE CALLED")
    print("Filename:", filename)

    filepath = os.path.join("output", filename)
    print("Filepath:", filepath)

    success, message = sync_file(filepath)

    print("Success:", success)
    print("Message:", message)
    print("=" * 60)

    if success:
        update_sync_status(filename, "SYNCED")
        write_log("SUCCESS", filename, "Configuration synced to file server.")
    else:
        update_sync_status(filename, "PENDING")
        write_log("FAILED", filename, message)

    return redirect(url_for("generated_files"))
# ---------------------------------------------------------

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )
