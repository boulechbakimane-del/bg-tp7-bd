# Flask (ch6 : slide 98), render_template (ch6 : slide 113),
# request (ch6 : slides 132 et 137), redirect (ch7 : slide 108)
from flask import Flask, render_template, request, redirect
# Step_1 : importation du connecteur flask_mysql (ch7 : slide 98)
from flaskext.mysql import MySQL

# Instanciation de l'application Flask (ch6 : slide 99)
app = Flask(__name__)

# Step_2 : instance du connecteur MySQL (ch7 : slide 99)
mysql = MySQL()

# Step_4 : configuration de la connexion (ch7 : slides 101-102)
app.config['MYSQL_DATABASE_HOST'] = 'localhost'
app.config['MYSQL_DATABASE_PORT'] = 3306
app.config['MYSQL_DATABASE_USER'] = 'root'
app.config['MYSQL_DATABASE_PASSWORD'] = 'pass_root'   # votre mot de passe MySQL
app.config['MYSQL_DATABASE_DB'] = 'db_persons'

# Step_3 : initialisation du connecteur avec l'application (ch7 : slide 100)
mysql.init_app(app)
# ---------- Exercice 15 : Sélection ----------
# Route "/" (ch6 : slide 101)
@app.route('/')
def index():
    conn = mysql.connect()      # connexion à la base (ch7 : slide 103)
    cursor = conn.cursor()      # création du curseur (ch7 : slide 103)
    cursor.execute('SELECT * FROM person')   # requête de lecture (ch7 : slide 46)

    data = cursor.fetchall()    # récupération des lignes en tuples (ch7 : slide 103)
    cursor.close()

    # Envoi de data au template (ch7 : slides 103-104)
    return render_template('index.html', data=data)

# ---------- Exercice 12 : Insertion ----------

# Affichage du formulaire d'ajout (ch6 : slides 105-108 et 113)
@app.route('/formAdd')
def formAdd():
    return render_template('formAdd.html')


# Route en POST (ch6 : slide 132 ; ch7 : slide 108)
@app.route('/addPerson', methods=["POST"])
def doAddPerson():
    # Récupération des données du formulaire (ch6 : slide 132 ; ch7 : slide 108)
    nom = request.form['valNom']
    prenom = request.form['valPrenom']
    points = request.form['valPoints']

    # Se connecter a la base de donnees (ch7 : slide 108)
    conn = mysql.connect()

    # On cree un curseur (ch7 : slide 108)
    cursor = conn.cursor()

    # Récupérer le max ID (max : hors cours)
    cursor.execute("SELECT max(id) FROM person")
    max_ID = cursor.fetchall()[0][0]
    new_ID = (max_ID or 0) + 1

    # On execute une requete SQL INSERT (ch7 : slides 46 et 108)
    cursor.execute(
        "INSERT INTO person (id, nom, pernom, point) VALUES (%s, %s, %s, %s)",
        (new_ID, nom, prenom, points)
    )

    # On confirme notre requete (ch7 : slide 108)
    conn.commit()

    # Retour au formulaire avec redirect (ch7 : slide 109)
    return redirect('/formAdd')


# ---------- Exercice 13 : Mise à jour ----------

# Affichage du formulaire de mise à jour (ch6 : slides 105-108 et 113)
@app.route('/formUpdate')
def formUpdate():
    return render_template('formUpdate.html')


@app.route('/updatePerson', methods=["POST"])
def doUpdatePerson():
    # Récupération des données du formulaire (ch6 : slide 132)
    id = request.form['valId']
    nom = request.form['valNom']
    prenom = request.form['valPrenom']
    points = request.form['valPoints']

    # Connexion et curseur (ch7 : slide 108)
    conn = mysql.connect()
    cursor = conn.cursor()

    # Requête UPDATE avec WHERE sur l'id (ch7 : slide 46)
    cursor.execute(
        "UPDATE person SET nom = %s, pernom = %s, point = %s WHERE id = %s",
        (nom, prenom, points, id)
    )

    conn.commit()     # on confirme la requête (ch7 : slide 108)
    cursor.close()    # fermeture du curseur (ch7 : slide 108)

    return redirect('/formUpdate')   # ch7 : slide 109


# ---------- Exercice 14 : Suppression ----------

# Affichage du formulaire de suppression (ch6 : slides 105-108 et 113)
@app.route('/formDelete')
def formDelete():
    return render_template('formDelete.html')


@app.route('/deletePerson', methods=["POST"])
def deletePerson():
    id = request.form['valId']       # ch6 : slide 132

    # Connexion et curseur (ch7 : slide 108)
    conn = mysql.connect()
    cursor = conn.cursor()

    # Requête DELETE avec WHERE sur l'id (ch7 : slide 46)
    cursor.execute("DELETE FROM person WHERE id = %s", (id,))

    conn.commit()     # ch7 : slide 108
    cursor.close()    # ch7 : slide 108

    return redirect('/formDelete')   # ch7 : slide 109


# Lancement du serveur sur le port 5000 (ch6 : slides 99 et 137)
if __name__ == '__main__':
    app.run(port=5000)