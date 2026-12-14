# Importation de Flask, render_template, request, redirect et url_for (TP6 : slides 98, 113, 132)
from flask import Flask, render_template, request, redirect, url_for

# Module json pour encoder les données en JSON (TP6 : slide 33)
import json

# Connecteur Flask_MySQL (TP7 : Exercice 12, slide 33)
from flaskext.mysql import MySQL

# Instanciation de l'application Flask (TP6 : slide 99)
app = Flask(__name__)

# Création de l'objet MySQL et configuration de la connexion (TP7 : Exercice 12)
mysql = MySQL()
app.config['MYSQL_DATABASE_HOST'] = 'localhost'
app.config['MYSQL_DATABASE_PORT'] = 3306
app.config['MYSQL_DATABASE_USER'] = 'root'
app.config['MYSQL_DATABASE_PASSWORD'] = 'pass_root'   # votre mot de passe MySQL
app.config['MYSQL_DATABASE_DB'] = 'db_persons'
mysql.init_app(app)


# Fonction qui lit la table person et retourne la liste "persons" (liste de dictionnaires : TP6 slide 32)
# (TP7 : Exercice 15, Sélection)
def lire_persons():
    conn = mysql.connect()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nom, pernom, point FROM person ORDER BY id")
    resultat = cursor.fetchall()   # tuple de tuples
    cursor.close()
    conn.close()

    persons = []
    # Boucle for sur les lignes SQL pour construire les dictionnaires
    for ligne in resultat:
        persons.append({
            "id": ligne[0],
            "nom": ligne[1],
            "prenom": ligne[2],
            "points": int(ligne[3] or 0)
        })
    return persons


# Fonction qui calcule le nombre de lignes et le total des points (TP6 : slide 41)
def calculer_resume(persons):
    lignes = len(persons)                         # TP6 : slide 26
    points = sum([p["points"] for p in persons])  # compréhension de liste, TP6 : slide 40
    return lignes, points                         # retour d'un tuple, TP6 : slide 28


# Fonction qui vérifie si un id existe dans la table person
def personne_existe(id_personne):
    conn = mysql.connect()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM person WHERE id = %s", (id_personne,))
    existe = cursor.fetchone() is not None
    cursor.close()
    conn.close()
    return existe


# ---------- Route "/" : affiche le tableau (TP6 : slide 101) ----------
@app.route("/")
def index():
    persons = lire_persons()
    lignes, points = calculer_resume(persons)
    return render_template("index.html", persons=persons, lignes=lignes, points=points)


# ---------- Route "/formAdd" : affiche le formulaire d'ajout (TP6 : slides 105-108) ----------
@app.route("/formAdd")
def formAdd():
    return render_template("formAdd.html")


# ---------- Route "/addPerson" : insertion dans la base (TP7 : Exercice 12, slide 33) ----------
@app.route("/addPerson", methods=["GET", "POST"])
def addPerson():
    if request.method == "POST":
        # Récupération des champs avec request.form (TP6 : slide 132)
        nom = request.form["nom"].strip()
        prenom = request.form["prenom"].strip()
        points_saisis = request.form["points"]

        # Si un champ est vide, on réaffiche le formulaire avec une erreur
        if nom == "" or prenom == "" or points_saisis == "":
            return render_template("formAdd.html", erreur="Tous les champs sont obligatoires.")

        try:
            points_int = int(points_saisis)
        except ValueError:
            return render_template("formAdd.html", erreur="Les points doivent etre un nombre entier.")

        conn = mysql.connect()
        cursor = conn.cursor()

        # Récupérer le max ID, la nouvelle ligne aura max(id) + 1
        cursor.execute("SELECT max(id) FROM person")
        max_ID = cursor.fetchall()[0][0]
        new_ID = (max_ID or 0) + 1

        # Requête SQL d'insertion (requête paramétrée avec %s)
        cursor.execute(
            "INSERT INTO person (id, nom, pernom, point) VALUES (%s, %s, %s, %s)",
            (new_ID, nom, prenom, points_int)
        )
        conn.commit()   # on confirme la requête
        cursor.close()
        conn.close()

        # Retour à la page d'accueil
        return redirect(url_for("index"))

    return render_template("formAdd.html")


# ---------- Route "/formUpdate" : affiche le formulaire de mise à jour (TP7 : Exercice 13, slide 36) ----------
@app.route("/formUpdate")
def formUpdate():
    return render_template("formUpdate.html")


# ---------- Route "/updatePerson" : mise à jour dans la base (TP7 : Exercice 13, slide 37) ----------
@app.route("/updatePerson", methods=["GET", "POST"])
def updatePerson():
    if request.method == "POST":
        id_saisi = request.form["id"]
        nom = request.form["nom"].strip()
        prenom = request.form["prenom"].strip()
        points_saisis = request.form["points"]

        if id_saisi == "" or nom == "" or prenom == "" or points_saisis == "":
            return render_template("formUpdate.html", erreur="Tous les champs sont obligatoires.")

        try:
            numero = int(id_saisi)
            points_int = int(points_saisis)
        except ValueError:
            return render_template("formUpdate.html", erreur="L'ID et les points doivent etre des nombres entiers.")

        # On vérifie que l'id existe dans la table
        if not personne_existe(numero):
            return render_template("formUpdate.html", erreur="Aucune ligne avec cet ID.")

        conn = mysql.connect()
        cursor = conn.cursor()
        # Requête UPDATE : le WHERE limite la modification à la ligne choisie
        cursor.execute(
            "UPDATE person SET nom = %s, pernom = %s, point = %s WHERE id = %s",
            (nom, prenom, points_int, numero)
        )
        conn.commit()
        cursor.close()
        conn.close()

        return redirect(url_for("index"))

    return render_template("formUpdate.html")


# ---------- Route "/formDelete" : affiche le formulaire de suppression (TP6 : slides 105-108) ----------
@app.route("/formDelete")
def formDelete():
    return render_template("formDelete.html")


# ---------- Route "/deletePerson" : suppression dans la base (TP7 : Exercice 14, slide 41) ----------
@app.route("/deletePerson", methods=["GET", "POST"])
def deletePerson():
    if request.method == "POST":
        id_saisi = request.form["id"]

        try:
            numero = int(id_saisi)
        except ValueError:
            return render_template("formDelete.html", erreur="L'ID doit etre un nombre entier.")

        # On vérifie que l'id existe dans la table
        if not personne_existe(numero):
            return render_template("formDelete.html", erreur="Aucune ligne avec cet ID.")

        conn = mysql.connect()
        cursor = conn.cursor()
        # Requête DELETE : le WHERE évite de supprimer toute la table
        cursor.execute("DELETE FROM person WHERE id = %s", (numero,))
        conn.commit()
        cursor.close()
        conn.close()

        return redirect(url_for("index"))

    return render_template("formDelete.html")


# ---------- Route "/dataJson" : affiche le contenu du tableau en JSON (TP6 : slides 105-108) ----------
# La diapo 49 du TP7 écrit "/dateJson" : on accepte les deux adresses.
@app.route("/dataJson")
@app.route("/dateJson")
def dataJson():
    persons = lire_persons()
    lignes, points = calculer_resume(persons)
    donnees = json.dumps({"data": persons, "lignes": lignes, "points": points}, ensure_ascii=False)
    # On passe le JSON au template (TP6 : slide 126)
    return render_template("dataJson.html", donnees=donnees)


# Lancement du serveur Flask (TP6 : slide 99)
if __name__ == "__main__":
    app.run(debug=True)