
from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3, requests
from datetime import date

app = Flask(__name__)
app.secret_key='secret'
DB='database.db'

def conn():
    return sqlite3.connect(DB)

def init_db():
    c=conn()
    c.execute('''CREATE TABLE IF NOT EXISTS patients(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fullname TEXT,dob TEXT,email TEXT,
    glucose REAL,haemoglobin REAL,cholesterol REAL,remarks TEXT)''')
    c.commit(); c.close()

def predict(g,h,c):
    if g>140:return 'High Diabetes Risk'
    if c>240:return 'High Cholesterol Risk'
    if h<12:return 'Possible Anemia Risk'
    return 'Normal Range'

@app.route('/')
def index():
    c=conn(); rows=c.execute('SELECT * FROM patients').fetchall(); c.close()
    return render_template('index.html', patients=rows)

@app.route('/add',methods=['GET','POST'])
def add():
    if request.method=='POST':
        remarks= predict(float(request.form['glucose']),float(request.form['haemoglobin']),float(request.form['cholesterol']))
        c=conn()
        c.execute('INSERT INTO patients(fullname,dob,email,glucose,haemoglobin,cholesterol,remarks) VALUES(?,?,?,?,?,?,?)',
        (request.form['fullname'],request.form['dob'],request.form['email'],request.form['glucose'],request.form['haemoglobin'],request.form['cholesterol'],remarks))
        c.commit(); c.close()
        return redirect('/')
    return render_template('form.html', patient=None)

@app.route('/edit/<int:id>',methods=['GET','POST'])
def edit(id):
    c=conn()
    if request.method=='POST':
        remarks= predict(float(request.form['glucose']),float(request.form['haemoglobin']),float(request.form['cholesterol']))
        c.execute('UPDATE patients SET fullname=?,dob=?,email=?,glucose=?,haemoglobin=?,cholesterol=?,remarks=? WHERE id=?',
        (request.form['fullname'],request.form['dob'],request.form['email'],request.form['glucose'],request.form['haemoglobin'],request.form['cholesterol'],remarks,id))
        c.commit(); c.close()
        return redirect('/')
    p=c.execute('SELECT * FROM patients WHERE id=?',(id,)).fetchone(); c.close()
    return render_template('form.html', patient=p)

@app.route('/delete/<int:id>')
def delete(id):
    c=conn(); c.execute('DELETE FROM patients WHERE id=?',(id,)); c.commit(); c.close()
    return redirect('/')

if __name__=='__main__':
    init_db()
    app.run(debug=True)
