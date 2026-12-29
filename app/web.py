import sqlite3
from flask import Flask, flash, jsonify, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash
from app.db import DEFAULT_DB_PATH, get_connection
from app import services

DEMO_USERS = {
    "admin": {"password_hash": generate_password_hash("admin123"), "role": "ALL", "display_name": "Efe Koc (Admin)"},
    "clerk": {"password_hash": generate_password_hash("clerk123"), "role": "CLERK", "display_name": "Service Clerk"},
    "ahmet": {"password_hash": generate_password_hash("tech123"), "role": "TECHNICIAN", "display_name": "Ahmet Yilmaz", "technician_id": 1},
    "zeynep": {"password_hash": generate_password_hash("tech123"), "role": "TECHNICIAN", "display_name": "Zeynep Kaya", "technician_id": 2},
    "ayse": {"password_hash": generate_password_hash("cust123"), "role": "CUSTOMER", "display_name": "Ayse Demir", "customer_id": 1},
    "burak": {"password_hash": generate_password_hash("cust123"), "role": "CUSTOMER", "display_name": "Burak Sahin", "customer_id": 2},
}


def create_app(db_path=None):
    app = Flask(__name__)
    app.secret_key = "se342-local-dev-key"
    app.config["DB_PATH"] = str(db_path or DEFAULT_DB_PATH)

    def db():
        return get_connection(app.config["DB_PATH"])

    def _current_role():
        if "role" in session:
            return session["role"]
        if app.config.get("TESTING"):
            return "ALL"
        return None

    def _require_roles(*allowed_roles):
        role = _current_role()
        if role is None:
            return False, redirect(url_for("login"))
        if role == "ALL" or role in allowed_roles:
            return True, None
        flash(f"Access denied: your role ({role}) is not allowed to perform this action.", "err")
        return False, (redirect(url_for("index")), 403)

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            username = (request.form.get("username") or "").strip().lower()
            password = request.form.get("password") or ""
            account = DEMO_USERS.get(username)
            if not account or not check_password_hash(account["password_hash"], password):
                flash("Invalid username or password.", "err")
                return redirect(url_for("login"))
            session.clear()
            session["user"] = username
            session["display_name"] = account["display_name"]
            session["role"] = account["role"]
            if "technician_id" in account:
                session["technician_id"] = account["technician_id"]
            if "customer_id" in account:
                session["customer_id"] = account["customer_id"]
            return redirect(url_for("index"))
        return render_template("login.html")

    @app.post("/logout")
    def logout():
        session.clear()
        flash("You have been signed out.", "ok")
        return redirect(url_for("login"))

    @app.route("/")
    def index():
        role = _current_role()
        if role is None:
            return redirect(url_for("login"))
        conn = db()
        try:
            default_tech = session.get("technician_id", 1)
            tech_id = request.args.get("tech_id", default=default_tech, type=int)
            f_status = request.args.get("filter_status", default="")
            f_priority = request.args.get("filter_priority", default="")
            f_tech = request.args.get("filter_tech_id", default="")
            f_from = request.args.get("date_from", default="")
            f_to = request.args.get("date_to", default="")
            try:
                filtered_report = services.filter_service_requests(
                    conn,
                    status=f_status,
                    priority=f_priority,
                    technician_id=f_tech,
                    date_from=f_from,
                    date_to=f_to,
                )
            except ValueError as exc:
                flash(str(exc), "err")
                filtered_report = {"items": [], "count": 0}

            all_requests = services.list_all_requests(conn)
            open_count = sum(1 for r in all_requests if r["status"] in services.OPEN_STATUSES)
            delivered_count = sum(1 for r in all_requests if r["status"] == "DELIVERED")

            return render_template(
                "index.html",
                customers=services.list_customers(conn),
                devices=services.list_devices(conn),
                technicians=services.list_technicians(conn),
                requests_list=all_requests,
                open_count=open_count,
                delivered_count=delivered_count,
                tech_open_requests=services.get_open_requests_by_technician(conn, tech_id),
                pending_quotes=services.get_pending_quotes(conn),
                selected_tech_id=tech_id,
                current_user=session.get("display_name", "Admin"),
                current_username=session.get("user", "admin"),
                current_role=role,
                filtered_report=filtered_report,
                all_statuses=services.ALL_STATUSES,
                all_priorities=services.ALL_PRIORITIES,
                filter_params={
                    "status": f_status,
                    "priority": f_priority,
                    "tech_id": f_tech,
                    "date_from": f_from,
                    "date_to": f_to,
                },
            )
        finally:
            conn.close()

    @app.get("/api/reports/filter")
    def filter_report_api():
        conn = db()
        try:
            result = services.filter_service_requests(
                conn,
                status=request.args.get("status"),
                priority=request.args.get("priority"),
                technician_id=request.args.get("technician_id"),
                date_from=request.args.get("date_from"),
                date_to=request.args.get("date_to"),
            )
            return jsonify(result), 200
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400
        finally:
            conn.close()

    @app.post("/requests")
    def create_request_route():
        ok, resp = _require_roles("CUSTOMER", "CLERK")
        if not ok:
            return resp
        conn = db()
        try:
            services.create_service_request(
                conn,
                request.form["customer_id"],
                request.form["device_id"],
                request.form["issue_description"],
                request.form.get("priority", "MEDIUM"),
            )
            flash("Service request created (OPEN).", "ok")
        except (ValueError, sqlite3.Error, KeyError) as exc:
            flash(str(exc), "err")
        finally:
            conn.close()
        return redirect(url_for("index"))

    @app.post("/requests/<int:request_id>/assign")
    def assign_route(request_id):
        ok, resp = _require_roles("CLERK")
        if not ok:
            return resp
        conn = db()
        try:
            services.assign_technician(conn, request_id, int(request.form["technician_id"]))
            flash(f"Request #{request_id} assigned.", "ok")
        except (ValueError, sqlite3.Error, KeyError) as exc:
            flash(str(exc), "err")
        finally:
            conn.close()
        return redirect(url_for("index"))

    @app.post("/requests/<int:request_id>/quote")
    def quote_route(request_id):
        ok, resp = _require_roles("TECHNICIAN")
        if not ok:
            return resp
        conn = db()
        try:
            services.create_quote(
                conn,
                request_id,
                int(request.form["technician_id"]),
                request.form["inspection_notes"],
                float(request.form["estimated_cost"]),
            )
            flash(f"Quote created for Request #{request_id}.", "ok")
        except (ValueError, sqlite3.Error, KeyError) as exc:
            flash(str(exc), "err")
        finally:
            conn.close()
        return redirect(url_for("index"))

    @app.post("/quotes/<int:quote_id>/decide")
    def decide_quote_route(quote_id):
        ok, resp = _require_roles("CUSTOMER")
        if not ok:
            return resp
        conn = db()
        try:
            decision = request.form["decision"]
            services.decide_quote(conn, quote_id, decision)
            flash(f"Quote #{quote_id} marked as {decision}.", "ok")
        except (ValueError, sqlite3.Error, KeyError) as exc:
            flash(str(exc), "err")
        finally:
            conn.close()
        return redirect(url_for("index"))

    @app.post("/requests/<int:request_id>/start-repair")
    def start_repair_route(request_id):
        ok, resp = _require_roles("TECHNICIAN")
        if not ok:
            return resp
        conn = db()
        try:
            services.start_repair(conn, request_id)
            flash(f"Repair started for Request #{request_id}.", "ok")
        except (ValueError, sqlite3.Error) as exc:
            flash(str(exc), "err")
        finally:
            conn.close()
        return redirect(url_for("index"))

    @app.post("/requests/<int:request_id>/complete-repair")
    def complete_repair_route(request_id):
        ok, resp = _require_roles("TECHNICIAN")
        if not ok:
            return resp
        conn = db()
        try:
            services.complete_repair(conn, request_id)
            flash(f"Repair completed for Request #{request_id}.", "ok")
        except (ValueError, sqlite3.Error) as exc:
            flash(str(exc), "err")
        finally:
            conn.close()
        return redirect(url_for("index"))

    @app.post("/requests/<int:request_id>/deliver")
    def deliver_route(request_id):
        ok, resp = _require_roles("CLERK")
        if not ok:
            return resp
        conn = db()
        try:
            services.deliver_device(conn, request_id)
            flash(f"Device delivered for Request #{request_id}.", "ok")
        except (ValueError, sqlite3.Error) as exc:
            flash(str(exc), "err")
        finally:
            conn.close()
        return redirect(url_for("index"))

    return app


if __name__ == "__main__":
    create_app().run(debug=False, port=5050)
