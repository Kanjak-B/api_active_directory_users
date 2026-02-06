# API pour utiliser les donnees des utilisateurs a partir de Active Directory

from flask import Flask, jsonify
from flask_cors import CORS
from ldap3 import Server, Connection, ALL

app = Flask(__name__)
CORS(app) # Autoriser les appels externes

# Parametres de connexion AD
AD_SERVER = "ldap://my-intranet.local"
AD_USER = "CN=Administrateur,CN=Users,DC=my-intranet,DC=local"
AD_PASSWORD = "Admin1234@"
AD_SEARCH_BASE = "OU=RH,OU=Utilisateurs,DC=my-intranet,DC=local"

@app.route("/users", methods=["GET"])
def get_users():
    try:
        # Connexion au serveur AD
        server = Server(AD_SERVER, get_info=ALL)
        conn = Connection(server, user=AD_USER, password=AD_PASSWORD, auto_bind=True)
        print("Connexion reussie !")

        # Recherche des utilisateurs avec TOUS les attributs nécessaires
        conn.search(AD_SEARCH_BASE, "(objectClass=user)", attributes=["cn", "sAMAccountName"])
        print(conn.entries)

        users = []
        for entry in conn.entries:
            users.append({
                "username": str(entry.sAMAccountName) if hasattr(entry, 'sAMAccountName') else None,
                "name": str(entry.cn) if hasattr(entry, 'cn') else None,
            })
        
        conn.unbind()
        print("Utilisateurs :", users)
        return jsonify(users)
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)