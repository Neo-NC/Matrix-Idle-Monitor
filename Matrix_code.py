import subprocess
import os

temps = None

def matrix(enlever) -> None:

    import sys
    import random

    os.environ["QT_QPA_PLATFORM"] = "xcb"    # permet la transparance et la creation de fenetre pour chaque ecran avec wyland

    from PyQt6.QtWidgets import QApplication, QWidget
    from PyQt6.QtCore import Qt, QTimer
    from PyQt6.QtGui import QPainter, QColor, QFont


#      CLASS MatrixWindow c'est cette class qui gère tout
#      de la creation de la fenetre a l'affichage continue
#             et la verification du timer
    class MatrixWindow(QWidget):

        def __init__(self, ecran, numero) -> None:
            super().__init__()

            self.numero = numero       # numero de l'ecran et de la fenetre 0,1,2...
            self.ecran = ecran          # parametre de l'ecran lui meme ou se trouve la fenetre
            self.geo = ecran.geometry()   # parametre de la geometry de l'ecran ou se trouve la fenetre

            # Transparence réelle de la fenêtre
            self.setAttribute(
                Qt.WidgetAttribute.WA_TranslucentBackground
            )

            # IMPORTANT :
            # ne pas utiliser FramelessWindowHint.
            # showFullScreen() enlève déjà la barre.    //tout cela ne marche pas sur un systeme utilisant wyland mais peut etre sur d'autre
            self.setGeometry(self.geo)

            self.police = QFont(FONT["police"], FONT["taille"])    # definit la police et la taille
            self.police.setStyleHint(QFont.StyleHint.Monospace)

            self.largeur_colonne = TAILLE_CASE
            self.hauteur_ligne = TAILLE_CASE

            # On utilise la largeur réelle de l'écran,
            # pas self.width() avant l'affichage.
            self.nombre_colonnes = (
                self.geo.width() // self.largeur_colonne  # trouve le nombre de colone disponible
            )

            # Position verticale indépendante de chaque colonne
            self.drops = [                                  #
                random.randint(-50, 0)                      #
                for _ in range(self.nombre_colonnes)        #
            ]                                               #

            # Toutes les lettres encore visibles
            self.lettres = []

            # Générateur indépendant pour chaque écran
            self.random = random.Random()
            self.random.seed()

            # Timer d'animation
            self.timer = QTimer(self)
            self.timer.timeout.connect(self.actualiser_matrix)   # permet l'actualisation tout les VITESSE
            self.timer.start(VITESSE)   # definit la vitesse des lettres

        def actualiser_matrix(self):

            def keyPressEvent(event, t=False):
                # Échap ferme toutes les fenêtres Matrix.
                if t == True:
                    QApplication.quit()
                elif event.key() == Qt.Key.Key_Escape:
                    QApplication.quit()
                else:
                    super().keyPressEvent(event)

            # regarde si la souris a bouger pour si oui tout fermer
            result = subprocess.check_output([
                "gdbus",
                "call",
                "--session",
                "--dest", "org.gnome.Mutter.IdleMonitor",
                "--object-path", "/org/gnome/Mutter/IdleMonitor/Core",
                "--method", "org.gnome.Mutter.IdleMonitor.GetIdletime"
            ]).decode()
            result = int(result.split()[1].replace(",", "").replace(")", ""))

            # check si la souri n'a pas bouger depuis longtemps comme ca le pc se met en veille
            # check si le temps deppasse 20min
            if result > 1_200_000:  # en miliseconde 1s=1_000ms donc 1_200_000ms//1000==1200s et 1200s//60==20min
                keyPressEvent(None, True)
                enlever()
            elif result < 1_000:   # si le code a ete lancer avant par azar alors il s'eteint ou si un mouvement a ete detecté
                global temps
                keyPressEvent(None, True)
                if temps > 600_000:
                    os.system("loginctl lock-session")
            temps = result
            
            # Ajouter une nouvelle lettre dans chaque colonne
            for colonne in range(self.nombre_colonnes):
                x = colonne * self.largeur_colonne
                y = self.drops[colonne] * self.hauteur_ligne


                # enregistre la lettre dans le tableau
                self.lettres.append({
                    "char": self.random.choice(CHARS),
                    "x": x,
                    "y": y,
                    "age": 0
                })

                # Quand la colonne passe sous l'écran,
                # elle peut repartir du haut aléatoirement en fonction de sa chance.
                if (
                    y > self.geo.height()
                    and self.random.random() > 0.975
                ):
                    self.drops[colonne] = self.random.randint(-20, 0)

                self.drops[colonne] += 1

            # Faire vieillir les lettres
            for lettre in self.lettres:
                lettre["age"] += 1      # en gros dire qu'elle ont dessendu d'une ligne

            # Supprimer les anciennes lettres
            self.lettres = [
                lettre
                for lettre in self.lettres
                if lettre["age"] <= DUREE_LETTRE
            ]

            # Demander à Qt de rappeler paintEvent()
            self.update()

        def paintEvent(self, event):
            peintre = QPainter(self)

            # Améliore le rendu du texte
            peintre.setRenderHint(
                QPainter.RenderHint.TextAntialiasing,
                True
            )

            # Voile noir semi-transparent :
            # on voit toujours le bureau derrière.
            peintre.fillRect(
                self.rect(),
                QColor(COULEUR_FOND[0], COULEUR_FOND[1], COULEUR_FOND[2], COULEUR_FOND[3]) #  couleur definit pour plus de personnalisation
            )

            peintre.setFont(self.police)

            for lettre in self.lettres:  # parcoure lettres (tableau) puis met un element dans lettre
                age = lettre["age"]

                # Les nouvelles lettres sont plus lumineuses.
                if age <= 1:
                    couleur = QColor(COULEUR_TEXT["lumineux"][0], 
                                     COULEUR_TEXT["lumineux"][1], 
                                     COULEUR_TEXT["lumineux"][2], 
                                     COULEUR_TEXT["lumineux"][3])
                # sinon couleur definit
                else:
                    alpha = max(
                        0,
                        TRANSPARENCE_TEXTE
                        - int(
                            age
                            * TRANSPARENCE_TEXTE
                            / DUREE_LETTRE
                        )
                    )

                    couleur = QColor(COULEUR_TEXT["suite"][0], 
                                     COULEUR_TEXT["suite"][1], 
                                     COULEUR_TEXT["suite"][2], 
                                     alpha)

                peintre.setPen(couleur)

                # ecris la lettre a sa place
                peintre.drawText(
                    lettre["x"],
                    lettre["y"],
                    lettre["char"]
                )

            peintre.end()

    CHARS = """"0123456789AZERTYUIOPMLKJHGFDSQWXCVBN&é"'(-è_çà)=*ù,;:!azertyuiopqsdfghjklmwxcvbn?§*$#@%"""      # caractère utilisée
    TAILLE_CASE = 20                                                                # taille d'espacement entre les lettres
    FONT = {"police" : "Monospace", "taille" : 14}
    DUREE_LETTRE = 30                                                               # durée où la lettre reste sur l'ecran
    VITESSE = 50                                                                    # 50 ms = environ 20 FPS
    TRANSPARENCE_FOND = 150                                                         # 0 = invisible, 255 = noir opaque
    COULEUR_FOND = [0, 0, 0, TRANSPARENCE_FOND]                                     # couleur de fond transparente
    TRANSPARENCE_TEXTE = 200                                                        # transparance du text 0 = invisible, 255 = très lumineux
    COULEUR_TEXT = {"lumineux" : [190, 255, 190, 240], "suite" : [0, 255, 70]}      # couleur des lettres "lumineux" == la premiere fois qu'elles apparaisse et "suite" pour le reste du temps

    app = QApplication(sys.argv)

    # Cacher la souris dans toute l'application.
    QApplication.setOverrideCursor(
        Qt.CursorShape.BlankCursor
    )

    fenetres = []

    for numero, ecran in enumerate(app.screens()):  # permet l'utilisation de plusieur ecran
        geo = ecran.geometry()

        fenetre = MatrixWindow(ecran, numero)

        # Indique d'abord la géométrie de l'écran ciblé.
        fenetre.setGeometry(geo)
        # plein ecran
        fenetre.showFullScreen()
        # memorise la fenetre
        fenetres.append(fenetre)

    code_sortie = app.exec()

    QApplication.restoreOverrideCursor()

    return code_sortie

def media_en_lecture():
    try:
        uid = os.getuid()
        environnement = os.environ.copy()

        environnement["XDG_RUNTIME_DIR"] = f"/run/user/{uid}"
        environnement["DBUS_SESSION_BUS_ADDRESS"] = (
            f"unix:path=/run/user/{uid}/bus"
        )

        # Liste les lecteurs disponibles
        resultat_lecteurs = subprocess.run(
            ["/usr/bin/playerctl", "--list-all"],
            capture_output=True,
            text=True,
            timeout=2,
            env=environnement
        )

        lecteurs = [
            lecteur.strip()
            for lecteur in resultat_lecteurs.stdout.splitlines()
            if lecteur.strip()
        ]

        print("Lecteurs détectés :", lecteurs)

        for lecteur in lecteurs:
            # Convertit le nom playerctl en nom de service D-Bus
            service = f"org.mpris.MediaPlayer2.{lecteur}"

            resultat = subprocess.run(
                [
                    "gdbus",
                    "call",
                    "--session",
                    "--dest", service,
                    "--object-path", "/org/mpris/MediaPlayer2",
                    "--method", "org.freedesktop.DBus.Properties.Get",
                    "org.mpris.MediaPlayer2.Player",
                    "PlaybackStatus"
                ],
                capture_output=True,
                text=True,
                timeout=2,
                env=environnement
            )

            sortie = resultat.stdout.strip()

            print("Service :", service)
            print("Sortie D-Bus :", repr(sortie))
            print("Erreur D-Bus :", repr(resultat.stderr))

            if "Playing" in sortie:
                return True

        return False

    except FileNotFoundError as erreur:
        print("Commande introuvable :", erreur)
        return False

    except subprocess.SubprocessError as erreur:
        print("Erreur durant la détection du média :", erreur)
        return False
    
def main():
    import time

    running = True

    while running:

        def enlever():
            os.system("systemctl suspend")

        result = subprocess.check_output([
            "gdbus",
            "call",
            "--session",
            "--dest",
            "org.gnome.Mutter.IdleMonitor",
            "--object-path",
            "/org/gnome/Mutter/IdleMonitor/Core",
            "--method",
            "org.gnome.Mutter.IdleMonitor.GetIdletime"
        ]).decode()

        result = int(
            result.split()[1]
            .replace(",", "")
            .replace(")", "")
        )

        if result > 5_000: # en miliseconde 1s=1_000ms donc 20_000ms//1000==20s et 20s//60~=0.3333min
            lecture_en_cours = media_en_lecture()

            if lecture_en_cours:
                time.sleep(5)
            else:
                matrix(enlever)

        time.sleep(5)


main()
