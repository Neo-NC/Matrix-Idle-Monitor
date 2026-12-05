<img width="1920" height="1080" alt="Capture d’écran du 2026-12-05 15-29-05" src="https://github.com/user-attachments/assets/0f0bfd9a-8d0f-4532-a0ce-ae77a97a78b4" />

![Screenshot of a comment on a GitHub issue showing an image, added in the Markdown, of an Octocat smiling and raising a tentacle.](images/Capture d’écran du 2026-12-05 15-29-05.png)

# **Matrix Idle Monitor**

**Français** | [Anglais](README.md)

Bonjour et bienvenue

Je vous présente Matrix Idle Monitor, un écran de veille personnel dont le code source est librement accessible.
Vous êtes autorisé à utiliser, modifier et réutiliser ce code pour vos propres projets.
Si vous souhaitez simplement installer et utiliser l’écran de veille, toutes les instructions nécessaires, 
de la création de l’exécutable jusqu’à son lancement automatique, se trouvent dans le chapitre III. 
Vous pouvez donc commencer directement par ce chapitre.
Je vous recommande néanmoins de lire les chapitres précédents. 
Ils vous permettront de mieux comprendre le fonctionnement de l’application 
et de personnaliser l’apparence de l’animation, sa vitesse, sa durée, ses couleurs et bien d’autres paramètres.

<ins>Ce guide est composé de trois chapitres :</ins>

Chapitre I : présentation, conception, fonctionnement et tests\
Chapitre II : personnalisation des paramètres\
Chapitre III : installation et lancement automatique


## Chapitre I : Présentation et fonctionnement

### 1. Environnement de développement

L’application a été développée et testée sous Linux Ubuntu 26.04.1 LTS, Resolute Raccoon.
Le gestionnaire d’affichage utilisé est Wayland. Celui-ci a posé plusieurs difficultés, notamment pour :

- gérer la transparence des fenêtres
- positionner précisément les fenêtres
- afficher une fenêtre différente sur chaque écran lorsqu’un environnement multi-écrans est détecté.

La version actuelle n’est pas encore prévue pour fonctionner correctement sous Windows. 
Cependant, une version compatible pourra être développée ultérieurement 
en fonction des demandes et des améliorations apportées au projet.

### 2. Principe de fonctionnement

Le principe de l’application est de remplacer le système classique de mise en veille de l’environnement utilisé.
À chaque ouverture de session, l’application se lance automatiquement en arrière-plan. 
Elle surveille alors le temps d’inactivité de l’utilisateur.
Lorsque la souris et le clavier n’ont pas été utilisés pendant une durée définie, 
l’effet Matrix se lance sur les écrans détectés.
Lorsque l’utilisateur reprend son activité, 
l’animation s’arrête et les fenêtres se ferment.
Pour modifier la durée d’inactivité, les couleurs, la vitesse ou l’apparence de l’animation, consultez le chapitre II.
