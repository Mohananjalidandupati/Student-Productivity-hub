from flask import Flask, render_template, request, redirect, session
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash


app = Flask(__name__)

app.secret_key = "student_productivity_secret_key"

DATABASE = "database.db"



# Database Connection
def get_db_connection():

    conn = sqlite3.connect(DATABASE)

    conn.row_factory = sqlite3.Row

    return conn





# Home
@app.route("/")
def home():

    return redirect("/login")







# Register
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]

        email = request.form["email"]

        password = request.form["password"]


        hashed_password = generate_password_hash(password)


        conn = get_db_connection()


        try:

            conn.execute(
                """
                INSERT INTO users
                (name,email,password)
                VALUES(?,?,?)
                """,
                (
                    name,
                    email,
                    hashed_password
                )
            )


            conn.commit()


        except sqlite3.IntegrityError:

            conn.close()

            return "Email already registered"


        conn.close()


        return redirect("/login")



    return render_template("register.html")









# Login
@app.route("/login", methods=["GET","POST"])
def login():


    if request.method == "POST":


        email = request.form["email"]

        password = request.form["password"]



        conn = get_db_connection()



        user = conn.execute(
            """
            SELECT *
            FROM users
            WHERE email=?
            """,
            (email,)
        ).fetchone()



        conn.close()



        if user:


            if check_password_hash(
                user["password"],
                password
            ):


                session["user_id"] = user["id"]

                session["user_name"] = user["name"]


                return redirect("/dashboard")



            else:

                return "Invalid Password"



        else:

            return "Email not registered"



    return render_template("login.html")









# Dashboard
@app.route("/dashboard")
def dashboard():


    if "user_id" not in session:

        return redirect("/login")



    user_id = session["user_id"]



    conn = get_db_connection()



    tasks = conn.execute(
        """
        SELECT *
        FROM tasks
        WHERE user_id=?
        ORDER BY id DESC
        """,
        (user_id,)
    ).fetchall()



    total_tasks = len(tasks)



    completed_tasks = conn.execute(
        """
        SELECT COUNT(*)
        FROM tasks
        WHERE user_id=?
        AND status='Completed'
        """,
        (user_id,)
    ).fetchone()[0]



    pending_tasks = total_tasks - completed_tasks



    conn.close()



    return render_template(
        "dashboard.html",
        user_name=session["user_name"],
        tasks=tasks,
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        pending_tasks=pending_tasks
    )









# Add Task
@app.route("/add_task", methods=["GET","POST"])
def add_task():


    if "user_id" not in session:

        return redirect("/login")



    if request.method == "POST":


        title = request.form["title"]

        description = request.form["description"]

        priority = request.form["priority"]

        due_date = request.form["due_date"]



        conn = get_db_connection()



        conn.execute(
            """
            INSERT INTO tasks
            (
            user_id,
            title,
            description,
            priority,
            due_date
            )
            VALUES(?,?,?,?,?)
            """,
            (
                session["user_id"],
                title,
                description,
                priority,
                due_date
            )
        )



        conn.commit()

        conn.close()



        return redirect("/dashboard")



    return render_template("add_task.html")









# Complete Task
@app.route("/complete/<int:id>")
def complete_task(id):


    if "user_id" not in session:

        return redirect("/login")



    conn = get_db_connection()



    conn.execute(
        """
        UPDATE tasks
        SET status='Completed'
        WHERE id=?
        """,
        (id,)
    )



    conn.commit()

    conn.close()



    return redirect("/dashboard")









# Delete Task
@app.route("/delete/<int:id>")
def delete_task(id):


    if "user_id" not in session:

        return redirect("/login")



    conn = get_db_connection()



    conn.execute(
        """
        DELETE FROM tasks
        WHERE id=?
        """,
        (id,)
    )



    conn.commit()

    conn.close()



    return redirect("/dashboard")









# Study Materials Page
@app.route("/study_materials")
def study_materials():


    if "user_id" not in session:

        return redirect("/login")



    conn = get_db_connection()



    materials = conn.execute(
        """
        SELECT *
        FROM study_materials
        WHERE user_id=?
        ORDER BY id DESC
        """,
        (session["user_id"],)
    ).fetchall()



    conn.close()



    return render_template(
        "study_materials.html",
        materials=materials
    )









# Add Study Material
@app.route("/add_material", methods=["POST"])
def add_material():


    if "user_id" not in session:

        return redirect("/login")



    subject = request.form["subject"]

    title = request.form["title"]

    resource = request.form["resource"]



    conn = get_db_connection()



    conn.execute(
        """
        INSERT INTO study_materials
        (
        user_id,
        subject,
        title,
        resource
        )
        VALUES(?,?,?,?)
        """,
        (
            session["user_id"],
            subject,
            title,
            resource
        )
    )



    conn.commit()

    conn.close()



    return redirect("/study_materials")









# Delete Study Material
@app.route("/delete_material/<int:id>")
def delete_material(id):


    if "user_id" not in session:

        return redirect("/login")



    conn = get_db_connection()



    conn.execute(
        """
        DELETE FROM study_materials
        WHERE id=?
        """,
        (id,)
    )



    conn.commit()

    conn.close()



    return redirect("/study_materials")


# ==========================
# Study Tracker
# ==========================

@app.route("/study_tracker")
def study_tracker():

    if "user_id" not in session:
        return redirect("/login")

    conn = get_db_connection()

    records = conn.execute(
        """
        SELECT *
        FROM study_tracker
        WHERE user_id=?
        ORDER BY id DESC
        """,
        (session["user_id"],)
    ).fetchall()

    total_hours = conn.execute(
        """
        SELECT SUM(hours)
        FROM study_tracker
        WHERE user_id=?
        """,
        (session["user_id"],)
    ).fetchone()[0]

    conn.close()

    if total_hours is None:
        total_hours = 0

    return render_template(
        "study_tracker.html",
        records=records,
        total_hours=total_hours
    )


@app.route("/add_study", methods=["POST"])
def add_study():

    if "user_id" not in session:
        return redirect("/login")

    subject = request.form["subject"]
    hours = request.form["hours"]
    study_date = request.form["study_date"]

    conn = get_db_connection()

    conn.execute(
        """
        INSERT INTO study_tracker
        (user_id, subject, hours, study_date)
        VALUES (?, ?, ?, ?)
        """,
        (
            session["user_id"],
            subject,
            hours,
            study_date
        )
    )

    conn.commit()
    conn.close()

    return redirect("/study_tracker")


@app.route("/delete_study/<int:id>")
def delete_study(id):

    if "user_id" not in session:
        return redirect("/login")

    conn = get_db_connection()

    conn.execute(
        """
        DELETE FROM study_tracker
        WHERE id=?
        """,
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/study_tracker")


# ==========================
# Student Profile
# ==========================

@app.route("/profile", methods=["GET", "POST"])
def profile():

    if "user_id" not in session:
        return redirect("/login")

    conn = get_db_connection()

    if request.method == "POST":

        name = request.form["name"]
        branch = request.form["branch"]
        year = request.form["year"]
        roll_no = request.form["roll_no"]
        phone = request.form["phone"]

        conn.execute("""
            UPDATE users
            SET
                name=?,
                branch=?,
                year=?,
                roll_no=?,
                phone=?
            WHERE id=?
        """,
        (
            name,
            branch,
            year,
            roll_no,
            phone,
            session["user_id"]
        ))

        conn.commit()

        session["user_name"] = name

    profile = conn.execute("""
        SELECT *
        FROM users
        WHERE id=?
    """,
    (session["user_id"],)
    ).fetchone()

    conn.close()

    return render_template(
        "profile.html",
        profile=profile
    )

# ==========================
# Assignment Tracker
# ==========================

@app.route("/assignments")
def assignments():

    if "user_id" not in session:
        return redirect("/login")

    conn = get_db_connection()

    assignments = conn.execute("""
        SELECT *
        FROM assignments
        WHERE user_id=?
        ORDER BY id DESC
    """,
    (session["user_id"],)
    ).fetchall()

    conn.close()

    return render_template(
        "assignments.html",
        assignments=assignments
    )


@app.route("/add_assignment", methods=["POST"])
def add_assignment():

    if "user_id" not in session:
        return redirect("/login")

    subject = request.form["subject"]
    title = request.form["title"]
    due_date = request.form["due_date"]

    conn = get_db_connection()

    conn.execute("""
        INSERT INTO assignments
        (
            user_id,
            subject,
            title,
            due_date
        )
        VALUES(?,?,?,?)
    """,
    (
        session["user_id"],
        subject,
        title,
        due_date
    ))

    conn.commit()
    conn.close()

    return redirect("/assignments")


@app.route("/complete_assignment/<int:id>")
def complete_assignment(id):

    if "user_id" not in session:
        return redirect("/login")

    conn = get_db_connection()

    conn.execute("""
        UPDATE assignments
        SET status='Completed'
        WHERE id=?
    """,
    (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/assignments")


@app.route("/delete_assignment/<int:id>")
def delete_assignment(id):

    if "user_id" not in session:
        return redirect("/login")

    conn = get_db_connection()

    conn.execute("""
        DELETE FROM assignments
        WHERE id=?
    """,
    (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/assignments")

# ==========================
# Attendance Tracker
# ==========================

@app.route("/attendance")
def attendance():

    if "user_id" not in session:
        return redirect("/login")

    conn = get_db_connection()

    attendance = conn.execute("""
        SELECT *
        FROM attendance
        WHERE user_id=?
        ORDER BY id DESC
    """,
    (session["user_id"],)
    ).fetchall()

    conn.close()

    return render_template(
        "attendance.html",
        attendance=attendance
    )


@app.route("/add_attendance", methods=["POST"])
def add_attendance():

    if "user_id" not in session:
        return redirect("/login")

    subject = request.form["subject"]
    total_classes = request.form["total_classes"]
    attended_classes = request.form["attended_classes"]

    conn = get_db_connection()

    conn.execute("""
        INSERT INTO attendance
        (
            user_id,
            subject,
            total_classes,
            attended_classes
        )
        VALUES(?,?,?,?)
    """,
    (
        session["user_id"],
        subject,
        total_classes,
        attended_classes
    ))

    conn.commit()
    conn.close()

    return redirect("/attendance")


@app.route("/delete_attendance/<int:id>")
def delete_attendance(id):

    if "user_id" not in session:
        return redirect("/login")

    conn = get_db_connection()

    conn.execute("""
        DELETE FROM attendance
        WHERE id=?
    """,
    (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/attendance")


# ==========================
# Timetable
# ==========================

@app.route("/timetable")
def timetable():

    if "user_id" not in session:
        return redirect("/login")

    conn = get_db_connection()

    timetable = conn.execute("""
        SELECT *
        FROM timetable
        WHERE user_id=?
        ORDER BY day,time
    """,
    (session["user_id"],)
    ).fetchall()

    conn.close()

    return render_template(
        "timetable.html",
        timetable=timetable
    )


@app.route("/add_timetable", methods=["POST"])
def add_timetable():

    if "user_id" not in session:
        return redirect("/login")

    day = request.form["day"]
    subject = request.form["subject"]
    time = request.form["time"]
    faculty = request.form["faculty"]
    room = request.form["room"]

    conn = get_db_connection()

    conn.execute("""
        INSERT INTO timetable
        (
            user_id,
            day,
            subject,
            time,
            faculty,
            room
        )
        VALUES(?,?,?,?,?,?)
    """,
    (
        session["user_id"],
        day,
        subject,
        time,
        faculty,
        room
    ))

    conn.commit()
    conn.close()

    return redirect("/timetable")


@app.route("/delete_timetable/<int:id>")
def delete_timetable(id):

    if "user_id" not in session:
        return redirect("/login")

    conn = get_db_connection()

    conn.execute("""
        DELETE FROM timetable
        WHERE id=?
    """,
    (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/timetable")



# ==========================
# Analytics Dashboard
# ==========================

@app.route("/analytics")
def analytics():

    if "user_id" not in session:
        return redirect("/login")

    conn = get_db_connection()

    user_id = session["user_id"]

    total_tasks = conn.execute("""
        SELECT COUNT(*)
        FROM tasks
        WHERE user_id=?
    """, (user_id,)).fetchone()[0]

    completed_tasks = conn.execute("""
        SELECT COUNT(*)
        FROM tasks
        WHERE user_id=?
        AND status='Completed'
    """, (user_id,)).fetchone()[0]

    pending_tasks = total_tasks - completed_tasks

    study_hours = conn.execute("""
        SELECT SUM(hours)
        FROM study_tracker
        WHERE user_id=?
    """, (user_id,)).fetchone()[0]

    if study_hours is None:
        study_hours = 0

    conn.close()

    return render_template(
        "analytics.html",
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        pending_tasks=pending_tasks,
        study_hours=study_hours
    )


# ==========================
# Pomodoro Timer
# ==========================

@app.route("/pomodoro")
def pomodoro():

    if "user_id" not in session:
        return redirect("/login")

    return render_template("pomodoro.html")


# ==========================
# Logout
# ==========================

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/login")


if __name__ == "__main__":
    app.run(debug=True)