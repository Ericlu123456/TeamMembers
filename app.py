import os

from flask import Flask, request, render_template, make_response
import sqlite3
app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/img'
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif'}
conn = sqlite3.connect('users.db')
cursor = conn.cursor()
cursor.execute("CREATE TABLE IF NOT EXISTS users(id TEXT PRIMARY KEY, password TEXT, name TEXT, birth TEXT, contact TEXT, intro TEXT)")
conn.commit()
conn.close()
class user:
    id=""
    name=""
    password=""
    birth=""
    contact=""
    intro=""
    def __init__(self,id,name,birth,contact,intro):
        self.id=id
        self.name=name
        self.birth=birth
        self.contact=contact
        self.intro=intro
    def passwords(self,password):
        self.password=password
    def check(self,password):
        return self.password == password
    def addtodatabase(self):
        privconn = sqlite3.connect('users.db')
        privcursor = privconn.cursor()
        privcursor.execute("INSERT INTO users(id, name, password, birth, contact, intro) VALUES(?,?,?,?,?,?)", (self.id ,self.name,self.password,self.birth,self.contact,self.intro))
        privconn.commit()
        privconn.close()
    def fetchfromdatabase(self):
        privconn = sqlite3.connect('users.db')
        privcursor = privconn.cursor()
        privcursor.execute("SELECT * FROM users WHERE id= ? ", ([self.id]))
        values = privcursor.fetchall()
        self.name=values[0][5]
        self.password=values[0][1]
        self.birth=values[0][2]
        self.contact=values[0][3]
        self.intro=values[0][4]
        privconn.close()

    def changeprofile(self):
        privconn = sqlite3.connect('users.db')
        privcursor = privconn.cursor()
        privcursor.execute("UPDATE users SET name=?, password=?, birth=?, contact=?, intro=? WHERE ID = ? ", (self.name,self.password,self.birth,self.contact,self.intro,self.id))
        privconn.commit()
        privconn.close()

def validationcheck(s):
    for x in s:
        if (x == '<') | (x== '>'):
            return False
    return True
@app.route('/')
def hello_world():  # put application's code here
    return render_template("index.html")

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'GET':
        return render_template("register.html")
    elif request.method == 'POST':
        id=request.form['id']
        password=request.form['password']
        if((validationcheck(password)==False)|(validationcheck(id)==False)): return "invalid character found!"
        newuser=user(id,"","","","")
        newuser.fetchfromdatabase()
        if(newuser.password != ""):
            return "account is already registered!"
        newuser.passwords(password)
        newuser.addtodatabase()
        return "success"

@app.route('/update', methods=['GET', 'POST'])
def update():
    if request.method == 'GET':
        if(request.cookies.get("id")==None):
            return "login first"
        return render_template("update.html")
    elif request.method == 'POST':
        id = request.cookies.get("id")
        name = request.form['name']
        password=request.form['password']
        contact = request.form['contact']
        intro = request.form['intro']
        birth = request.form['birth']
        if ((validationcheck(password) == False) | (validationcheck(name) == False) | (validationcheck(contact) == False)| (validationcheck(intro) == False)| (validationcheck(birth) == False) ): return "invalid character found!"
        newuser=user(id, name,  birth, contact, intro)
        newuser.passwords(password)
        newuser.changeprofile()
        return "success"

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return render_template("login.html")
    elif request.method == 'POST':
        id=request.form['id']
        password=request.form['password']
        newuser=user(id,"","","","")
        newuser.fetchfromdatabase()
        if newuser.check(password):
            resp = make_response("success")
            resp.set_cookie("id", id)
            return resp
        else:
            return "fail"

@app.route('/user/<id>')
def show_user(id):
    newuser=user(id,"","","","")
    newuser.fetchfromdatabase()
    return render_template("userprofile.html", user=newuser)

@app.route('/users')
def show_users():
    privconn = sqlite3.connect('users.db')
    privcursor = privconn.cursor()
    privcursor.execute("SELECT * FROM users")
    values = privcursor.fetchall()
    privconn.close()
    for row in values:
        print(row)
    return render_template("users.html", values=values)

if __name__ == '__main__':
    app.run()
