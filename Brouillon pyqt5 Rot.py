import importlib.util
import json
import socket as sk
import sys
import threading
import time
from pathlib import Path

from PyQt5.QtCore import Qt, QObject, pyqtSignal
from PyQt5.QtWidgets import (QApplication, QWidget, QHBoxLayout, QVBoxLayout, QLineEdit,
                             QPlainTextEdit, QPushButton, QLabel, QFileDialog, QMessageBox,
                             QListWidget, QGroupBox, QSplitter)

DOSSIER = Path(__file__).resolve().parent


def charger(fichier, nom):
    spec = importlib.util.spec_from_file_location(nom, DOSSIER / fichier)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


Securer = charger("Securer_beta_V1_1.py", "securer")
Rome = charger("Rome v1.0.0.py", "rome")


class Pont(QObject):
    """Les threads réseau émettent ce signal ; Qt le livre dans le thread de l'interface."""
    message = pyqtSignal(str, str)   # adresse, texte brut


class ServeurGUI(Rome.Serveur):
    """Ton Serveur, sans la boucle input() : les messages sortent par un signal Qt."""

    def __init__(self, adresse, port, pont):
        super().__init__(adresse, port, nb_oreilles=5, time=600)
        self.pont = pont

    def demarrer(self):
        self.element.setsockopt(sk.SOL_SOCKET, sk.SO_REUSEADDR, 1)
        self.element.bind((self.adresse, self.port))
        self.element.listen(self.écout)
        self.clients = {}
        self.verrou = threading.Lock()
        self.actif = True
        threading.Thread(target=self._accepter_clients, daemon=True).start()

    def _gerer_client(self, conn, addr):
        tampon = b""
        try:
            while self.actif:
                data = conn.recv(self.octets)
                if not data:
                    break
                tampon += data
                while b"\n" in tampon:               # un message = une ligne
                    ligne, tampon = tampon.split(b"\n", 1)
                    self.pont.message.emit(f"{addr[0]}:{addr[1]}", ligne.decode(self.norme))
            if tampon.strip():
                self.pont.message.emit(f"{addr[0]}:{addr[1]}", tampon.decode(self.norme))
        except OSError:
            pass
        finally:
            with self.verrou:
                self.clients.pop(conn, None)
            conn.close()

    def arreter(self):
        try:
            self.element.shutdown(sk.SHUT_RDWR)      # réveille accept()
        except OSError:
            pass
        super().arreter()


def lire_qr(chemin):
    """Retourne (texte, erreur)."""
    try:
        import cv2
        import numpy as np
    except ImportError:
        return None, "opencv-python n'est pas installé : colle le JSON à la main."
    img = cv2.imdecode(np.fromfile(chemin, dtype=np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        return None, "Image illisible."
    texte, _, _ = cv2.QRCodeDetector().detectAndDecode(img)
    return (texte, None) if texte else (None, "Aucun QR détecté dans l'image.")


class AppRome(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Rome – Réception et déchiffrement")
        self.resize(1050, 680)
        self.op = Securer.Opérateur("Rome")
        self.serveur = None
        self.recus = []
        self.pont = Pont()
        self.pont.message.connect(self.nouveau_message)
        self._ui()

    def _ui(self):
        racine = QVBoxLayout(self)

        # ----- barre serveur -----
        haut = QHBoxLayout()
        self.e_ip, self.e_port = QLineEdit("0.0.0.0"), QLineEdit("12345")
        self.e_port.setMaximumWidth(80)
        self.btn_srv = QPushButton("▶  Lancer Rome")
        self.btn_srv.clicked.connect(self.basculer)
        self.lbl_statut = QLabel("Serveur arrêté.")
        for w in (QLabel("Adresse"), self.e_ip, QLabel("Port"), self.e_port, self.btn_srv):
            haut.addWidget(w)
        haut.addWidget(self.lbl_statut, 1)
        racine.addLayout(haut)

        # ----- corps -----
        coupe = QSplitter(Qt.Horizontal)
        racine.addWidget(coupe, 1)

        boite = QGroupBox("Reçus")
        lg = QVBoxLayout(boite)
        self.liste = QListWidget()
        self.liste.currentRowChanged.connect(self.choisir)
        lg.addWidget(self.liste)
        coupe.addWidget(boite)

        droite = QWidget()
        d = QVBoxLayout(droite)
        d.addWidget(QLabel("Nombres reçus (modifiable)"))
        self.t_nombres = QPlainTextEdit()
        self.t_nombres.setMaximumHeight(110)
        d.addWidget(self.t_nombres)

        ligne = QHBoxLayout()
        ligne.addWidget(QLabel("Clé JSON (du QR)"), 1)
        b_qr = QPushButton("📷  Ouvrir l'image du QR")
        b_qr.clicked.connect(self.ouvrir_qr)
        ligne.addWidget(b_qr)
        d.addLayout(ligne)
        self.t_json = QPlainTextEdit()
        self.t_json.setMaximumHeight(140)
        d.addWidget(self.t_json)

        b_dec = QPushButton("🔓  Déchiffrer l'ordonnance")
        b_dec.setMinimumHeight(38)
        b_dec.clicked.connect(self.dechiffrer)
        d.addWidget(b_dec)

        self.lbl_patient = QLabel("")
        self.lbl_patient.setStyleSheet("font-weight: bold;")
        d.addWidget(self.lbl_patient)
        self.t_res = QPlainTextEdit()
        self.t_res.setReadOnly(True)
        d.addWidget(self.t_res, 1)
        coupe.addWidget(droite)
        coupe.setSizes([300, 750])

    # ----- serveur -----
    def basculer(self):
        if self.serveur:
            self.serveur.arreter()
            self.serveur = None
            self.btn_srv.setText("▶  Lancer Rome")
            self.lbl_statut.setText("Serveur arrêté.")
            return
        try:
            s = ServeurGUI(self.e_ip.text().strip(), int(self.e_port.text()), self.pont)
            s.demarrer()
        except Exception as e:
            QMessageBox.critical(self, "Serveur", f"Impossible de démarrer : {e}")
            return
        self.serveur = s
        self.btn_srv.setText("■  Arrêter")
        self.lbl_statut.setText(f"En écoute sur {s.adresse}:{s.port}")

    def nouveau_message(self, addr, brut):
        id_, nombres = brut.split("#", 1) if "#" in brut else ("?", brut)
        nombres = nombres.split()
        self.recus.append({"id": id_.strip(), "nombres": nombres})
        self.liste.addItem(f"{time.strftime('%H:%M:%S')} · id …{id_.strip()[-6:]} · {len(nombres)} nombres")
        self.liste.scrollToBottom()

    def choisir(self, ligne):
        if 0 <= ligne < len(self.recus):
            self.t_nombres.setPlainText(" ".join(self.recus[ligne]["nombres"]))

    # ----- déchiffrement -----
    def ouvrir_qr(self):
        chemin, _ = QFileDialog.getOpenFileName(self, "Image du QR", "", "Images (*.png *.jpg *.jpeg)")
        if not chemin:
            return
        texte, err = lire_qr(chemin)
        if err:
            QMessageBox.information(self, "QR", err)
            return
        self.t_json.setPlainText(texte)

    def dechiffrer(self):
        nombres = self.t_nombres.toPlainText().split()
        try:
            data = json.loads(self.t_json.toPlainText())
            corres = data.get("Correspondants", data)
        except Exception as e:
            QMessageBox.critical(self, "JSON", f"Clé JSON invalide : {e}")
            return
        if not nombres:
            QMessageBox.warning(self, "Nombres", "Sélectionne un message reçu ou colle des nombres.")
            return

        ligne = self.liste.currentRow()
        if ligne >= 0 and "id" in data and str(data["id"]) != self.recus[ligne]["id"]:
            self.lbl_statut.setText("⚠ L'id du QR ne correspond pas au message sélectionné.")

        res = self.op.arrange(nombres, corres)
        if not isinstance(res, str):
            QMessageBox.critical(self, "Déchiffrement",
                                 f"La clé ne correspond pas à ces nombres (nombre inconnu : {res}).")
            return
        patient = " ".join(str(data.get(k, "")) for k in ("Prenom", "Nom")).strip()
        self.lbl_patient.setText(f"Patient : {patient}" if patient else "")
        self.t_res.setPlainText(res)

    def closeEvent(self, event):
        if self.serveur:
            self.serveur.arreter()
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    fen = AppRome()
    fen.show()
    sys.exit(app.exec_())