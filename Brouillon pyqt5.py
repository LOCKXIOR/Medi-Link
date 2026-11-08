
import importlib.util
import json
import os
import sys
import threading
import time
from pathlib import Path

from PIL import Image
from PyQt5.QtCore import Qt, QObject, pyqtSignal
from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtWidgets import (QApplication, QWidget, QHBoxLayout, QVBoxLayout, QFormLayout,
                             QLineEdit, QPlainTextEdit, QPushButton, QLabel, QFileDialog,
                             QMessageBox, QGroupBox)

DOSSIER = Path(__file__).resolve().parent


def charger(fichier, nom):
    spec = importlib.util.spec_from_file_location(nom, DOSSIER / fichier)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


Securer = charger("Securer_beta_V1_1.py", "securer")
GenQR = charger("Gen_QR_build26102026.py", "gen_qr")
Paysans = charger("Paysans v1.0.0.py", "paysans")


class Pont(QObject):
    """Permet au thread d'envoi de parler à l'interface en toute sécurité."""
    statut = pyqtSignal(str)


def pil_vers_pixmap(pil):
    pil = pil.convert("RGB")
    w, h = pil.size
    qimg = QImage(pil.tobytes(), w, h, 3 * w, QImage.Format_RGB888).copy()
    return QPixmap.fromImage(qimg)


class AppPaysans(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Paysans – Ordonnance chiffrée")
        self.resize(960, 620)
        self.op = Securer.Opérateur("Paysans", firest=int(time.time() * 1000))
        self.gen = GenQR.GénérateurQR()
        self.json_cle = None
        self.pont = Pont()
        self.pont.statut.connect(self.maj_statut)
        self._ui()

    def _ui(self):
        racine = QHBoxLayout(self)

        # ----- gauche -----
        gauche = QVBoxLayout()
        form = QFormLayout()
        self.e_nom, self.e_prenom = QLineEdit(), QLineEdit()
        self.e_ip, self.e_port = QLineEdit("192.168.1.79"), QLineEdit("12345")
        form.addRow("Nom", self.e_nom)
        form.addRow("Prénom", self.e_prenom)
        form.addRow("Adresse de Rome", self.e_ip)
        form.addRow("Port", self.e_port)
        gauche.addLayout(form)

        gauche.addWidget(QLabel("Ordonnance"))
        self.txt = QPlainTextEdit()
        self.txt.setPlaceholderText("Écris l'ordonnance ici…")
        gauche.addWidget(self.txt, 1)

        self.btn = QPushButton("🔒  Chiffrer, envoyer à Rome et générer le QR")
        self.btn.setMinimumHeight(40)
        self.btn.clicked.connect(self.envoyer)
        gauche.addWidget(self.btn)

        self.lbl_statut = QLabel("Prêt.")
        self.lbl_statut.setWordWrap(True)
        gauche.addWidget(self.lbl_statut)
        racine.addLayout(gauche, 3)

        # ----- droite -----
        boite = QGroupBox("QR de déchiffrement")
        droite = QVBoxLayout(boite)
        self.lbl_qr = QLabel("(apparaît après l'envoi)")
        self.lbl_qr.setAlignment(Qt.AlignCenter)
        self.lbl_qr.setMinimumSize(340, 340)
        droite.addWidget(self.lbl_qr)
        b1 = QPushButton("💾  Enregistrer le QR")
        b1.clicked.connect(self.enregistrer_qr)
        b2 = QPushButton("📋  Copier le JSON")
        b2.clicked.connect(self.copier_json)
        droite.addWidget(b1)
        droite.addWidget(b2)
        droite.addStretch()
        racine.addWidget(boite, 2)

    def maj_statut(self, texte):
        self.lbl_statut.setText(texte)
        self.btn.setEnabled(True)

    # ----- actions -----
    def envoyer(self):
        texte = self.txt.toPlainText().strip()
        if not texte:
            QMessageBox.warning(self, "Vide", "Écris d'abord l'ordonnance.")
            return
        try:
            port = int(self.e_port.text())
        except ValueError:
            QMessageBox.critical(self, "Port", "Le port doit être un nombre.")
            return

        res = self.op.mix(texte)
        if not isinstance(res, tuple):
            QMessageBox.critical(self, "Chiffrement", f"Échec : {res}")
            return
        liste = res[1]

        js = self.op.donner_json_med(nom=self.e_nom.text().strip(),
                                     prenom=self.e_prenom.text().strip(),
                                     indentation=None)  # compact → QR plus petit
        try:
            id_ = json.loads(js).get("id", "?")
        except Exception:
            QMessageBox.critical(self, "JSON", f"JSON invalide : {js}")
            return

        # QR d'abord : si la clé ne tient pas dans un QR, on n'envoie rien
        try:
            img = self.gen.transforme(js)
            pil = img.get_image().convert("RGB").resize((340, 340), Image.NEAREST)
        except Exception as e:
            QMessageBox.critical(self, "QR", f"Impossible de générer le QR (clé trop longue ?) :\n{e}")
            return
        self.json_cle = js
        self.lbl_qr.setPixmap(pil_vers_pixmap(pil))

        message = f"{id_}#{' '.join(liste)}\n"
        self.btn.setEnabled(False)
        self.lbl_statut.setText("Envoi en cours…")
        threading.Thread(target=self._envoi, args=(self.e_ip.text().strip(), port, message, id_),
                         daemon=True).start()

    def _envoi(self, adresse, port, message, id_):
        try:
            c = Paysans.Client(adresse, port, time=8)
            c.element.settimeout(c.timeout)
            c.element.connect((c.adresse, c.port))
            try:
                accueil = c.element.recv(c.octets).decode(c.norme)
            except Exception:
                accueil = ""
            if "plein" in accueil.lower():
                raise ConnectionError("Rome est plein, réessaie dans un instant.")
            c.element.sendall(message.encode(c.norme))
            c.element.close()
            self.pont.statut.emit(f"✅ Envoyé à Rome (id {id_}). Garde le QR : il est la seule clé.")
        except Exception as e:
            self.pont.statut.emit(f"❌ Envoi impossible : {e}")

    def enregistrer_qr(self):
        if not self.json_cle:
            QMessageBox.information(self, "QR", "Aucun QR à enregistrer.")
            return
        chemin, _ = QFileDialog.getSaveFileName(self, "Enregistrer le QR", "ordonnance_qr.png",
                                                "PNG (*.png);;JPEG (*.jpg)")
        if not chemin:
            return
        base, ext = os.path.splitext(chemin)
        r = self.gen.enregistre(base, ext.lstrip(".") or "png")
        self.lbl_statut.setText(f"QR enregistré : {chemin}" if r == "Done" else f"Erreur : {r}")

    def copier_json(self):
        if self.json_cle:
            QApplication.clipboard().setText(self.json_cle)
            self.lbl_statut.setText("JSON copié.")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    fen = AppPaysans()
    fen.show()
    sys.exit(app.exec_())