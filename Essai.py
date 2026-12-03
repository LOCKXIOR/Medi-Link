from Aaliyah import Aaliyah
from PyQt5.QtWidgets import*
import os
import threading
from PyQt5.QtGui import QIcon
from Securer_betaV1_3 import Opérateur
from Paysansv2 import Client
from Gen_QR_build26102026 import GénérateurQR
import time
import json

class UI:
    def __init__(self, app, nom_opé, adresse):
        
        app.setStyleSheet("""
                    QLineEdit {
                        border-radius : 0px;
                    }
                    QWidget {
                        background-color : #ffffff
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
        
        self.Lia = Aaliyah("Décider de quel message est bon")
        
        # Erreurs et threads de gestion
        self.il_y_a_erreur = (False, 0)
        self.messages_erreur = {1 : ["connexion"], 2 : ["Aucune ordonnance"]}
        
        self.CAlo = QErrorMessage()
        self.thread_err = threading.Thread(target=self.erreurs, args=())
        self.thread_err.start() 
        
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
            self.opérateur.a = int(données[0])
            self.opérateur.b = int(données[1])
            self.opérateur.id_donnable = int(données[2])
                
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
        if self.eto_ui.connecté == True:
            Nom = self.nom.text()
            Prenom = self.prenom.text()
            Notes = self.boite_de_texte.toPlainText()
            Ordonnance = self.boite_de_texte1.toPlainText()
            if not Ordonnance:
                self.il_y_a_erreur = (True, 2)
                self.erreurs()
                
            if not Notes:
                Sécurisé = self.opérateur.mix(Ordonnance)
                Sécurisé_a_envoyer = Sécurisé[0]
                print(Sécurisé_a_envoyer)
                try:
                    jonson = self.opérateur.donner_json_med(Nom, Prenom)
                    self.qr_code.transforme(jonson)
                except Exception as not_e_1:
                    print(Sécurisé_a_envoyer)
                    print(f"Erreur : {not_e_1}")
            else:
                Sécurisé = self.opérateur.mix(Ordonnance)
                Sécurisé_a_envoyer = Sécurisé[0]
                print(Sécurisé_a_envoyer)
                try:
                    jonson = self.opérateur.donner_json_med(Nom, Prenom, Notes)
                    self.qr_code.transforme(jonson)
                except Exception as not_e_2:
                    print(Sécurisé_a_envoyer)
                    print(f"Erreur : {not_e_2}")

            if self.Lia.trained :
                try:
                    self.eto_ui._sendé(Sécurisé_a_envoyer)
                except Exception as ee:
                    self.chemin_endroit.setText(f"Erreur de connexion : {ee}")

                self.chemin_endroit.setText(os.getcwd())
                self.qr_code.enregistre(f"QR_{Nom}_{Prenom}")
            
                self.opérateur.sauvegarder()
            
                print(jonson)
            else:
                print("Ten : 0")
                try:
                    self.eto_ui._sendé(Sécurisé_a_envoyer)
                except Exception as ee:
                    self.chemin_endroit.setText(f"Erreur de connexion : {ee}")

                self.chemin_endroit.setText(os.getcwd())
                self.qr_code.enregistre(f"QR_{Nom}_{Prenom}")
            
                self.opérateur.sauvegarder()
            
                print(jonson)
        else:
           self.il_y_a_erreur = (True, 1)

    def clean_nono(self):
        self.clean("nono")
    
    def erreurs(self):
        if self.il_y_a_erreur[0]:
            self.CAlo.showMessage(self.messages_erreur[self.il_y_a_erreur[1]][0])
            self.chemin_endroit.setText("Erreur")
        time.sleep(2)
        self.chemin_endroit.setText("")
        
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
        Lor = UI(app,"ick", "127.0.0.1")
        Lor.launch()    
    except Exception as e:
        print(f"Erreur : {e}")
