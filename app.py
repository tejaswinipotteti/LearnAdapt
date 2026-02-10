from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "abc"

# DATABASE CONNECTION
def db():
    return sqlite3.connect("database.db")

# CREATE TABLES
def create_tables():
    con = db()
    cur = con.cursor()

    # student info
    cur.execute("CREATE TABLE IF NOT EXISTS students(name TEXT, subject TEXT)")

    # modules
    cur.execute("CREATE TABLE IF NOT EXISTS modules(subject TEXT, module TEXT, level TEXT)")

    con.commit()
    con.close()

create_tables()

# ADD MODULES (ONLY ONCE)
def insert_modules():
    con = db()
    cur = con.cursor()

    # Check if modules already exist
    count = cur.execute("SELECT COUNT(*) FROM modules").fetchone()[0]
    if count > 0:
        con.close()
        return

    data = [

    # DSA
    ("DSA","Arrays","Beginner"),
    ("DSA","Linked List","Intermediate"),
    ("DSA","Graphs","Advanced"),

    # DBMS
    ("DBMS","SQL Basics","Beginner"),
    ("DBMS","Normalization","Intermediate"),
    ("DBMS","Transactions","Advanced"),

    # OOPs
    ("OOPs","Classes & Objects","Beginner"),
    ("OOPs","Inheritance","Intermediate"),
    ("OOPs","Exception Handling","Advanced"),

    # OS
    ("OS","Processes","Beginner"),
    ("OS","Scheduling","Intermediate"),
    ("OS","Memory Management","Advanced")
    ]

    for d in data:
        cur.execute("INSERT INTO modules VALUES(?,?,?)", d)

    con.commit()
    con.close()

insert_modules()

# HOME PAGE

@app.route("/", methods=["GET","POST"])
def home():

    if request.method == "POST":

        name = request.form["name"]
        subject = request.form["subject"]

        session["name"] = name
        session["subject"] = subject

        con = db()
        cur = con.cursor()
        cur.execute("INSERT INTO students VALUES(?,?)", (name, subject))
        con.commit()
        con.close()

        return redirect("/quiz")

    return render_template("home.html")


# QUIZ PAGE #
@app.route("/quiz", methods=["GET","POST"])
def quiz():
    # Basic quizzes per subject (basic level)
    QUESTIONS = {
        "DSA": [
            {"q": "Which data structure uses FIFO order?", "choices": ["Stack", "Queue", "Tree", "Graph"], "a": 1},
            {"q": "Which traversal visits left, root, right?", "choices": ["Preorder", "Inorder", "Postorder", "Level order"], "a": 1},
            {"q": "What is the average time complexity of binary search?", "choices": ["O(n)", "O(log n)", "O(n log n)", "O(1)"], "a": 1}
        ],
        "DBMS": [
            {"q": "Which SQL keyword is used to filter rows?", "choices": ["GROUP BY", "ORDER BY", "WHERE", "HAVING"], "a": 2},
            {"q": "What does ACID stand for in databases?", "choices": ["Atomicity, Consistency, Isolation, Durability", "Allocation, Consistency, Indexing, Durability", "Access, Control, Integrity, Durability", "Atomicity, Control, Isolation, Distribution"], "a": 0},
            {"q": "Which normal form removes repeating groups?", "choices": ["1NF", "2NF", "3NF", "BCNF"], "a": 0}
        ],
        "OOPs": [
            {"q": "Which principle allows a subclass to be treated as its parent type?", "choices": ["Encapsulation", "Abstraction", "Polymorphism", "Inheritance"], "a": 3},
            {"q": "Which access modifier hides internal details?", "choices": ["public", "private", "static", "final"], "a": 1},
            {"q": "What is it called when a method has the same name but different parameters?", "choices": ["Overriding", "Overloading", "Abstraction", "Encapsulation"], "a": 1}
        ],
        "OS": [
            {"q": "Which scheduler is responsible for selecting next process to run?", "choices": ["Long-term scheduler", "Short-term scheduler", "Medium-term scheduler", "I/O scheduler"], "a": 1},
            {"q": "What does CPU burst refer to?", "choices": ["I/O intensive period", "Time taken for context switch", "Period when process uses CPU", "Time spent waiting"], "a": 2},
            {"q": "Which memory allocation technique can cause fragmentation?", "choices": ["Paging", "Segmentation", "Contiguous allocation", "Virtual memory"], "a": 2}
        ]
    }

    # ensure subject in session

    subject = session.get("subject")
    if not subject:
        return redirect("/")

    questions = QUESTIONS.get(subject, [])

    if request.method == "POST":

        # evaluate answers
        correct = 0
        for i, q in enumerate(questions):
            name = f"q{i}"
            ans = request.form.get(name)
            if ans is None:
                continue
            try:
                if int(ans) == q["a"]:
                    correct += 1
            except ValueError:
                continue

        total = len(questions) if questions else 1
        score = int((correct / total) * 100)

        if score >= 80:
            level = "Advanced"
        elif score >= 50:
            level = "Intermediate"
        else:
            level = "Beginner"

        return redirect(f"/recommend/{level}")

    return render_template("quiz.html", questions=questions, subject=subject)


# RECOMMENDATION PAGE #
@app.route("/recommend/<level>")
def recommend(level):

    subject = session["subject"]

    con = db()
    cur = con.cursor()

    modules = cur.execute(
        "SELECT module FROM modules WHERE subject=? AND level=?",
        (subject, level)
    ).fetchall()

    con.close()

    return render_template("recommend.html", modules=modules, level=level)

# RUN 
app.run(host='127.0.0.1', port=5500, debug=True, use_reloader=False)
