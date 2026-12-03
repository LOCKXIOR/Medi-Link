from PyQt5.QtWidgets import*
import os
import threading
from PyQt5.QtGui import QIcon
from Securer_betaV1_3 import Opérateur
from Paysansv2 import Client
from Gen_QR_build26102026 import GénérateurQR
import time

class UI:
    def __init__(self,app, nom_opé, adresse):
        
        app.setStyleSheet("""
                    QLineEdit {
                        border-radius : 5px;
                    }
                    QWidget {
                        background-color : #CCBEAB
                    }
                    QPlainTextEdit {
                        background-color : #E6E6E6;
                        border-radius : 20px;
                        padding : 10px 20px
                    }
                    QPushButton {
                        background-color : #940000;
                        border-radius : 10px;
                        margin : 5px;
                        color : white
                    }
                    QPushButton:hover {
                        background-color : #590000
                    }
                    QPushButton#Envoi {
                        background-color : #0c5eb0
                    }
                    QPushButton#Envoi:hover {
                        background-color : #124175
                    }
                    
                      """)
        
        # Connexion
        self.eto_ui = Client(adresse)
        self.connexion = threading.Thread(target=self.eto_ui.launch, args=())
        self.connexion.start()
        
        # Le générateur de QR
        self.qr_code = GénérateurQR(nom_opé)
        
        # truc utiles pour le json
        self.le_json = {}
        
        self.opérateur = Opérateur(nom_opé)
        données = self.opérateur.charger()
        try:
            self.opérateur.a = données[0]
            self.opérateur.b = données[1]
            self.opérateur.id_donnable = données[2]
        except TypeError:
            print("Erreur chargement de données")
        
        self.app = app
        self.window = QWidget()
        self.window.setFixedSize(1250,800)
        self.layout = QFormLayout()
        
        self.logo=os.path.join(os.path.dirname(__file__),"logo.ico")
        self.window.setWindowIcon(QIcon(self.logo))
        
        self.nom, self.prenom = QLineEdit(), QLineEdit()
        self.nom.setPlaceholderText("Entrez le nom du client...")
        self.prenom.setPlaceholderText("Prenom du client...")
        
        self.boite_de_texte = QPlainTextEdit()
        self.boite_de_texte.setPlaceholderText("Notes...")
        
        self.boite_de_texte1 = QPlainTextEdit()
        self.boite_de_texte1.setPlaceholderText("Ordonnance...")
        
        self.bouton_de_nettoyage_de_notes = QPushButton("🗒️ Nettoyer la note ")
        self.bouton_de_nettoyage_de_notes.setFixedSize(250,60)
        self.bouton_de_nettoyage_de_notes.clicked.connect(self.clean_nono)
        
        self.bouton_de_validation_dordonnance = QPushButton("Envoyer l'ordonnance")
        self.bouton_de_validation_dordonnance.setObjectName("Envoi")
        self.bouton_de_validation_dordonnance.setFixedSize(1200,60)
        self.bouton_de_validation_dordonnance.clicked.connect(self.noter)
        
        self.bouton_de_nettoyage_dordonnance = QPushButton("🗒️ Nettoyer l'ordonnance")
        self.bouton_de_nettoyage_dordonnance.setFixedSize(930,60)
        self.bouton_de_nettoyage_dordonnance.clicked.connect(self.clean_ordo)
        
        self.chemin_endroit = QLabel()
        
        self.layout.addRow("Nom :", self.nom)
        self.layout.addRow("Prenom :", self.prenom)
        self.layout.addRow(self.boite_de_texte, self.boite_de_texte1)
        self.layout.addRow(self.bouton_de_nettoyage_de_notes,self.bouton_de_nettoyage_dordonnance)
        self.layout.addRow(self.bouton_de_validation_dordonnance)
        self.layout.addRow(self.chemin_endroit)
        self.window.setLayout(self.layout)
        
    def launch(self):
        self.window.show()
        self.app.exec_()
        
    def noter(self):
        Nom = self.nom.text()
        Prenom = self.prenom.text()
        Notes = self.boite_de_texte.toPlainText()
        Ordonnance = self.boite_de_texte1.toPlainText()
        if not Notes:
            Sécurisé = self.opérateur.mix(Ordonnance)
            Sécurisé_a_envoyer = Sécurisé[0]
            jonson = self.opérateur.donner_json_med(Nom, Prenom)
            self.qr_code.transforme(jonson)
        else:
            Sécurisé = self.opérateur.mix(Ordonnance)
            Sécurisé_a_envoyer = Sécurisé[0]
            jonson = self.opérateur.donner_json_med(Nom, Prenom, Notes)
            self.qr_code.transforme(jonson)
        
        try:
            envoi = threading.Thread(target=self.eto_ui._sendé, args=(Sécurisé_a_envoyer,))
            envoi.start()
    
        except OSError:
            self.chemin_endroit.setText("Erreur de connexion")

        self.chemin_endroit.setText(os.getcwd())
        self.qr_code.enregistre(f"QR_{Nom}_{Prenom}")
        
        self.opérateur.sauvegarder()
    
    def clean_nono(self):
        self.clean("nono")
    
    def clean_ordo(self):
        self.clean("ordo")
    
    def clean(self, bouton):
        if bouton == "nono":
            self.boite_de_texte.setPlainText("")
        elif bouton == "ordo":
            self.boite_de_texte1.setPlainText("")

    
if __name__ == "__main__":
    app = QApplication([])
    try :
        a = input("Adresse : ")
        Lor = UI(app,"ick", a)
        Lor.launch()    
    except Exception as e:
        print(f"Erreur : {e}")
        

    