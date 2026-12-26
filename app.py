from flask import Flask, render_template, request, redirect, url_for
import json
import os

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
USERS_FILE = os.path.join(BASE_DIR, "users.json")


# =========================================================
# DERSLER
# =========================================================

DERSLER = {
    "EA": [
        "League of Legends İlmihali",
        "Seçmeli Unsurlar - 1",
        "Seçmeli Runeterra:Fizyoloji",
        "Runeterra Tarihi"
    ],

    "O": [
        "Seçmeli Unsurlar - 1",
        "Seçmeli Unsurlar - 2",
        "Şampiyonların Özellikleri"
    ],

    "H": [
        "Seçmeli Runeterra:Fizyolojisi",
        "Runeterra Tarihi",
        "Runeterra:Bölgeler ve Şampiyonlar"
    ]
}


# =========================================================
# BOŞ NOT YAPISI
# =========================================================

def empty_grades():
    return {
        "1_donem": {
            "yazili1": None,
            "yazili2": None,
            "perf1": None,
            "perf2": None
        },
        "2_donem": {
            "yazili1": None,
            "yazili2": None,
            "perf1": None,
            "perf2": None,
            "proje": None
        }
    }


def create_student_grades(area):
    return {
        ders: empty_grades()
        for ders in DERSLER[area]
    }


# =========================================================
# BAŞLANGIÇ KULLANICILARI
# =========================================================

def init_users():

    if not os.path.exists(USERS_FILE):

        users = {

            "Talha": {
                "password": "0627",
                "role": "admin",
                "grades": {}
            },

            "Yiğit": {
                "password": "0205",
                "role": "student",
                "level": "3. Seviye",
                "area": "O",
                "grades": create_student_grades("O")
            },

            "Berke": {
                "password": "0895",
                "role": "student",
                "level": "3. Seviye",
                "area": "EA",
                "grades": create_student_grades("EA")
            },

            "Emre": {
                "password": "1234",
                "role": "student",
                "level": "3. Seviye",
                "area": "O",
                "grades": create_student_grades("O")
            },

            "Mert": {
                "password": "0389",
                "role": "student",
                "level": "3. Seviye",
                "area": "H",
                "grades": create_student_grades("H")
            }
        }

        with open(USERS_FILE, "w", encoding="utf-8") as f:
            json.dump(users, f, ensure_ascii=False, indent=2)


def load_users():
    init_users()

    with open(USERS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_users(users):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=2)


# =========================================================
# ORTALAMA
# =========================================================

def avg(grades):
    vals = [
        v for v in grades.values()
        if isinstance(v, (int, float))
    ]

    return round(sum(vals) / len(vals), 2) if vals else 0


def year_average(grades):
    a1 = avg(grades["1_donem"])
    a2 = avg(grades["2_donem"])

    if not any(
        isinstance(v, (int, float))
        for v in grades["1_donem"].values()
    ):
        return a2

    if not any(
        isinstance(v, (int, float))
        for v in grades["2_donem"].values()
    ):
        return a1

    return round((a1 + a2) / 2, 2)


# =========================================================
# GİRİŞ
# =========================================================

@app.route("/", methods=["GET", "POST"])
def login():

    users = load_users()

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        if (
            username in users
            and users[username]["password"] == password
        ):

            if users[username]["role"] == "admin":
                return redirect(
                    url_for("admin_panel", username=username)
                )

            return redirect(
                url_for("student_panel", username=username)
            )

        return "Hatalı giriş!"

    return render_template("login.html")


# =========================================================
# ÇIKIŞ
# =========================================================

@app.route("/logout")
def logout():
    return redirect(url_for("login"))


# =========================================================
# ÖĞRENCİ PANELİ
# =========================================================

@app.route("/student/<username>")
def student_panel(username):

    users = load_users()

    if username not in users:
        return "Kullanıcı bulunamadı!"

    user = users[username]

    if user["role"] != "student":
        return "Yetkisiz!"

    return render_template(
        "student.html",
        username=username,
        level=user["level"],
        area=user["area"],
        dersler=DERSLER[user["area"]],
        grades=user["grades"]
    )


# =========================================================
# ADMIN PANELİ
# =========================================================

@app.route("/admin/<username>", methods=["GET", "POST"])
def admin_panel(username):

    users = load_users()

    if (
        username not in users
        or users[username]["role"] != "admin"
    ):
        return "Yetkisiz!"

    if request.method == "POST":

        form_type = request.form.get("form_type")

        for student_name, info in users.items():

            if info["role"] != "student":
                continue

            area = info["area"]

            for ders in DERSLER[area]:

                if form_type == "1":

                    for key in [
                        "yazili1",
                        "yazili2",
                        "perf1",
                        "perf2"
                    ]:

                        field_name = (
                            f"grades_1_{student_name}_{ders}_{key}"
                        )

                        value = request.form.get(field_name)

                        if value is not None:

                            value = value.strip()

                            if value == "":
                                info["grades"][ders]["1_donem"][key] = None
                            else:
                                try:
                                    info["grades"][ders]["1_donem"][key] = float(value)
                                except ValueError:
                                    pass

                elif form_type == "2":

                    for key in [
                        "yazili1",
                        "yazili2",
                        "perf1",
                        "perf2",
                        "proje"
                    ]:

                        field_name = (
                            f"grades_2_{student_name}_{ders}_{key}"
                        )

                        value = request.form.get(field_name)

                        if value is not None:

                            value = value.strip()

                            if value == "":
                                info["grades"][ders]["2_donem"][key] = None
                            else:
                                try:
                                    info["grades"][ders]["2_donem"][key] = float(value)
                                except ValueError:
                                    pass

        save_users(users)

        return redirect(
            url_for("admin_panel", username=username)
        )

    return render_template(
        "admin.html",
        users=users,
        username=username,
        dersler=DERSLER
    )


# =========================================================
# ÇALIŞTIR
# =========================================================

if __name__ == "__main__":
    app.run(debug=True)