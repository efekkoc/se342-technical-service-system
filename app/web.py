import sqlite3
from flask import Flask, flash, jsonify, redirect, render_template, request, session, url_for
from app.db import DEFAULT_DB_PATH, get_connection
from app import services


def create_app(db_path=None):
    app = Flask(__name__)
    app.secret_key = "se342-local-dev-key"
    app.config["DB_PATH"] = str(db_path or DEFAULT_DB_PATH)

    def db():
        return get_connection(app.config["DB_PATH"])

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            username = (request.form.get("username") or "").strip()
            role = request.form.get("role", "ALL")
            if not username:
                flash("Username is required.", "err")
                return redirect(url_for("login"))
            if role not in ("ALL", "CUSTOMER", "CLERK", "TECHNICIAN"):
                flash("Invalid role selected.", "err")
                return redirect(url_for("login"))
            session["user"] = username
            session["role"] = role
            flash(f"Signed in as {username} ({role}).", "ok")
            return redirect(url_for("index"))
        return render_template("login.html")

    @app.post("/logout")
    def logout():
        session.clear()
        flash("Signed out.", "ok")
        return redirect(url_for("login"))

    @app.route("/")
    def index():
        conn = db()
        try:
            tech_id = request.args.get("tech_id", default=1, type=int)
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

            return render_template(
                "index.html",
                customers=services.list_customers(conn),
                devices=services.list_devices(conn),
                technicians=services.list_technicians(conn),
                requests_list=services.list_all_requests(conn),
                tech_open_requests=services.get_open_requests_by_technician(conn, tech_id),
                pending_quotes=services.get_pending_quotes(conn),
                selected_tech_id=tech_id,
                current_user=session.get("user", "efekoc"),
                current_role=session.get("role", "ALL"),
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
