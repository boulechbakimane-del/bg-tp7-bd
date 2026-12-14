from flask import Flask, render_template, request, redirect
# Step_1
from flaskext.mysql import MySQL

app = Flask(__name__)

# Step_2
mysql = MySQL()

# Step_4 : configuration de la connexion
app.config['MYSQL_DATABASE_HOST'] = 'localhost'
app.config['MYSQL_DATABASE_PORT'] = 3306
app.config['MYSQL_DATABASE_USER'] = 'root'
app.config['MYSQL_DATABASE_PASSWORD'] = 'pass_root'   # votre mot de passe MySQL
app.config['MYSQL_DATABASE_DB'] = 'db_persons'

# Step_3
mysql.init_app(app)


@app.route('/')
def index():
    return redirect('/formAdd')


# ---------- Exercice 12 : Insertion ----------

@app.route('/formAdd')
def formAdd():
    return render_template('formAdd.html')


@app.route('/addPerson', methods=["POST"])
def doAddPerson():
    # Récupération des données du formulaire
    nom = request.form['valNom']
    prenom = request.form['valPrenom']
    points = request.form['valPoints']

    # Se connecter a la base de donnees
    conn = mysql.connect()

    # On cree un curseur
    cursor = conn.cursor()

    # Récupérer le max ID
    cursor.execute("SELECT max(id) FROM person")
    max_ID = cursor.fetchall()[0][0]
    new_ID = (max_ID or 0) + 1

    # On execute une requete SQL
    cursor.execute(
        "INSERT INTO person (id, nom, pernom, point) VALUES (%s, %s, %s, %s)",
        (new_ID, nom, prenom, points)
    )

    # On confirme notre requete
    conn.commit()

    return redirect('/formAdd')


# ---------- Exercice 13 : Mise à jour ----------

@app.route('/formUpdate')
def formUpdate():
    return render_template('formUpdate.html')


@app.route('/updatePerson', methods=["POST"])
def doUpdatePerson():
    id = request.form['valId']
    nom = request.form['valNom']
    prenom = request.form['valPrenom']
    points = request.form['valPoints']

    conn = mysql.connect()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE person SET nom = %s, pernom = %s, point = %s WHERE id = %s",
        (nom, prenom, points, id)
    )

    conn.commit()
    cursor.close()

    return redirect('/formUpdate')


# ---------- Exercice 14 : Suppression ----------

@app.route('/formDelete')
def formDelete():
    return render_template('formDelete.html')


@app.route('/deletePerson', methods=["POST"])
def deletePerson():
    id = request.form['valId']

    conn = mysql.connect()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM person WHERE id = %s", (id,))

    conn.commit()
    cursor.close()

    return redirect('/formDelete')


if __name__ == '__main__':
    app.run(port=5000)