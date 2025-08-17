from flask import Flask, request, redirect, render_template, url_for
from config import get_db_connection, s3_client, S3_BUCKET

app = Flask(__name__)


@app.route('/')
def index():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM usuarios;")
    usuarios = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('index.html', usuarios=usuarios)

@app.route('/add', methods=['GET', 'POST'])
def add_user():
    if request.method == 'POST':
        nombre = request.form['nombre']
        correo = request.form['correo']
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("INSERT INTO usuarios (nombre, correo) VALUES (%s, %s);", (nombre, correo))
        conn.commit()
        cur.close()
        conn.close()
        return redirect(url_for('index'))
    return render_template('add_user.html')

@app.route('/update/<int:id>', methods=['GET', 'POST'])
def update_user(id):
    conn = get_db_connection()
    cur = conn.cursor()
    if request.method == 'POST':
        nombre = request.form['nombre']
        correo = request.form['correo']
        cur.execute("UPDATE usuarios SET nombre=%s, correo=%s WHERE id=%s;", (nombre, correo, id))
        conn.commit()
        cur.close()
        conn.close()
        return redirect(url_for('index'))
    cur.execute("SELECT * FROM usuarios WHERE id=%s;", (id,))
    usuario = cur.fetchone()
    cur.close()
    conn.close()
    return render_template('update_user.html', usuario=usuario)

@app.route('/delete/<int:id>')
def delete_user(id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM usuarios WHERE id=%s;", (id,))
    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for('index'))


@app.route('/upload', methods=['GET','POST'])
def upload_file():
    if request.method == 'POST':
        file = request.files['file']
        s3_client.upload_fileobj(file, S3_BUCKET, file.filename)
        return "Archivo subido a S3"
    return render_template('upload.html')

if __name__ == '__main__':
    app.run(debug=True)
