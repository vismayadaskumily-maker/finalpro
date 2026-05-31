from flask import Flask, request
from flask_mysqldb import MySQL
import bcrypt

app = Flask(__name__)

app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = '123@Vismaya!'
app.config['MYSQL_DB'] = 'finalprojects'

mysql = MySQL(app)

@app.route('/')
def home():
    return "Home Page"

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        hashed = bcrypt.hashpw(
            password.encode(),
            bcrypt.gensalt()
        )

        cursor = mysql.connection.cursor()

        cursor.execute(
            "INSERT INTO users(username,password) VALUES(%s,%s)",
            (username, hashed)
        )

        mysql.connection.commit()

        return "User Registered"

    return '''
    <form method="POST">
        Username: <input type="text" name="username"><br>
        Password: <input type="password" name="password"><br>
        <input type="submit">
    </form>
    '''

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        cursor = mysql.connection.cursor()

        cursor.execute(
            "SELECT password FROM users WHERE username=%s",
            (username,)
        )

        user = cursor.fetchone()

        if user:
            stored_password = user[0].encode()

            if bcrypt.checkpw(
                password.encode(),
                stored_password
            ):
                return "Login Successful"

        return "Invalid Credentials"

    return '''
    <form method="POST">
        Username: <input type="text" name="username"><br>
        Password: <input type="password" name="password"><br>
        <input type="submit">
    </form>
    '''
@app.route('/tasks', methods=['GET', 'POST'])
def tasks():

    cursor = mysql.connection.cursor()

    if request.method == 'POST':

        task = request.form['task']

        cursor.execute(
            "INSERT INTO tasks(task) VALUES(%s)",
            (task,)
        )

        mysql.connection.commit()

    cursor.execute("SELECT * FROM tasks")

    all_tasks = cursor.fetchall()

    output = ""

    for t in all_tasks:

       output += f"""
<p>
Task: {t[1]} <br>
Status: {t[2]} <br>

<a href='/done/{t[0]}'>Done</a>

<a href='/delete/{t[0]}'>Delete</a>
</p>
<hr>
"""

    return f'''
    <h2>Task Manager</h2>

    <form method="POST">
        <input type="text" name="task">
        <input type="submit" value="Add Task">
    </form>

    {output}
    '''

@app.route('/delete/<int:id>')
def delete(id):

    cursor = mysql.connection.cursor()

    cursor.execute(
        "DELETE FROM tasks WHERE id=%s",
        (id,)
    )

    mysql.connection.commit()

    return "Task Deleted <br><a href='/tasks'>Back</a>"

@app.route('/done/<int:id>')
def done(id):

    cursor = mysql.connection.cursor()

    cursor.execute(
        "UPDATE tasks SET status='Completed' WHERE id=%s",
        (id,)
    )

    mysql.connection.commit()

    return "Task Completed <br><a href='/tasks'>Back</a>"

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000, debug=True)