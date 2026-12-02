"""Catalogue des textes affichés. Le français sert de texte source."""

LANGUES = {"fr":"Français","en":"English","ru":"Русский"}
_langue = "fr"


def langue_actuelle():
    return _langue


def choisir_langue(code):
    global _langue
    _langue = code if isinstance(code,str) and code in LANGUES else "fr"


def t(source, **valeurs):
    traductions = TRADUCTIONS.get(source)
    if traductions is not None and _langue!="fr":
        source = traductions[0 if _langue=="en" else 1]
    return source.format(**valeurs) if valeurs else source


def secondes(valeur):
    texte = f"{valeur:.1f}"
    return texte if _langue=="en" else texte.replace(".",",")


TRADUCTIONS = {
    "Jouer": ("Play","Играть"),
    "Chapitres": ("Chapters","Главы"),
    "Chapitre I": ("Chapter I","Глава I"),
    "Chapitre II": ("Chapter II","Глава II"),
    "Le réveil": ("The Awakening","Пробуждение"),
    "La lettre": ("The Letter","Письмо"),
    "Terminer le chapitre I": ("Complete Chapter I","Пройди первую главу"),
    "Police": ("Police","Полиция"),
    "Brendan": ("Brendan","Брендан"),
    "Fin véritable": ("True Ending","Истинная концовка"),
    "Veilleurs distraits, davantage de bouteilles": ("Slower detection, more bottles","Тебя замечают медленнее, бутылок больше"),
    "Alerte rapide, bouteilles rares": ("Faster detection, fewer bottles","Тебя замечают быстрее, бутылок меньше"),
    "Nouvelle Partie": ("New Game","Новая игра"),
    "Paramètres": ("Settings","Настройки"),
    "Crédits": ("Credits","Авторы"),
    "Quitter": ("Quit","Выход"),
    "Difficulté": ("Difficulty","Сложность"),
    "Simple": ("Easy","Лёгкая"),
    "Normale": ("Normal","Обычная"),
    "Difficile": ("Hard","Высокая"),
    "Zombies plus lents, ravitaillement et sentiers continus":
        ("Slower zombies, extra supplies and clear trails","Медленные зомби, больше припасов, видимые тропы"),
    "L’expérience standard": ("The standard experience","Стандартные правила игры"),
    "Réactions rapides, fabrication et dégagement plus exigeants":
        ("Quicker reactions, tougher crafting and escapes","Быстрые зомби, сложнее изготовление и побег из захвата"),
    "Retour": ("Back","Назад"),
    "Affichage": ("Display","Экран"),
    "Son": ("Sound","Звук"),
    "Contrôles": ("Controls","Управление"),
    "Langue": ("Language","Язык"),
    "Langue du jeu": ("Game language","Язык игры"),
    "Choisis une langue, puis sauvegarde.": ("Choose a language, then save.","Выбери язык и нажми «Сохранить»."),
    "Sauvegarder": ("Save","Сохранить"),
    "Paramètres enregistrés": ("Settings saved","Настройки сохранены"),
    "Enregistrement impossible": ("Could not save settings","Не удалось сохранить настройки"),
    "Résolution": ("Resolution","Разрешение"),
    "Bureau  ·  {w} × {h}": ("Desktop  ·  {w} × {h}","Рабочий стол  ·  {w} × {h}"),
    "Fenêtre": ("Window","Окно"),
    "Plein écran": ("Fullscreen","Полный экран"),
    "Mode fenêtré": ("Windowed","Оконный режим"),
    "Afficher les FPS   ·   {etat}": ("Show FPS   ·   {etat}","Показывать FPS   ·   {etat}"),
    "Oui": ("Yes","Да"),
    "Non": ("No","Нет"),
    "Volume général": ("Master volume","Общая громкость"),
    "Muet": ("Mute","Без звука"),
    "Maximum": ("Maximum","Максимум"),
    "Disposition du clavier": ("Keyboard layout","Схема управления"),
    "Déplacement": ("Movement","Движение"),
    "Flèches": ("Arrow keys","Стрелки"),
    "Personnalisé": ("Custom","Своя раскладка"),
    "Haut": ("Up","Вверх"),
    "Bas": ("Down","Вниз"),
    "Gauche": ("Left","Влево"),
    "Droite": ("Right","Вправо"),
    "Appuie sur une touche": ("Press a key","Нажми клавишу"),
    "{touche}  Inventaire": ("{touche}  Inventory","{touche}  Инвентарь"),
    "{touche}  Interagir     ·     Maj  Sprint":
        ("{touche}  Interact     ·     Shift  Sprint","{touche}  Действие     ·     Shift  Бег"),
    "Clic droit maintenu  ·  Viser": ("Hold right mouse button  ·  Aim","Удерживай ПКМ  ·  Прицеливание"),
    "Entrée": ("Enter","Enter"),
    "Entrée pavé": ("Numpad Enter","Enter на доп. клавиатуре"),
    "Échap": ("Esc","Esc"),
    "Espace": ("Space","Пробел"),
    "Maj gauche": ("Left Shift","Левый Shift"),
    "Maj droite": ("Right Shift","Правый Shift"),
    "Pause": ("Pause","Пауза"),
    "Reprendre": ("Resume","Продолжить"),
    "Continuer": ("Continue","Продолжить"),
    "Recommencer": ("Restart","Начать заново"),
    "Menu principal": ("Main menu","Главное меню"),
    "Échap  Reprendre": ("Esc  Resume","Esc  Продолжить"),
    "Niveau {niveau}": ("Level {niveau}","Уровень {niveau}"),
    "Retour au niveau {niveau}": ("Return to level {niveau}","Возвращение на уровень {niveau}"),
    "Niveau {niveau}  ·  {lieu}": ("Level {niveau}  ·  {lieu}","Уровень {niveau}  ·  {lieu}"),
    "Dans les abysses": ("Into the Depths","В бездне"),
    "Le jardin": ("The Garden","Сад"),
    "La forêt": ("The Forest","Лес"),
    "Vous reconnaissez les lieux.": ("You recognise this place.","Ты узнаёшь это место."),
    "Sous les branches, le bruit du complexe s’éteint.":
        ("Under the branches, the compound falls silent.","Под ветвями затихает шум комплекса."),
    "L’air extérieur a une odeur de pluie.": ("The air outside smells of rain.","На улице пахнет дождём."),
    "Vous reprenez connaissance au sous-sol. Votre nom vous échappe.":
        ("You wake in the basement. You can’t remember your name.","Ты приходишь в себя в подвале. Ты не помнишь своего имени."),
    "Chargement": ("Loading","Загрузка"),
    "Tracé du labyrinthe": ("Laying out the maze","Планировка лабиринта"),
    "Éclairage des galeries": ("Lighting the corridors","Освещение коридоров"),
    "Mise en place des patrouilles": ("Setting up patrols","Расстановка патрулей"),
    "Tracé des sentiers et choix des bâtiments": ("Laying out paths and buildings","Расстановка зданий и троп"),
    "Préparation du décor et des intérieurs": ("Preparing the grounds and interiors","Подготовка сада и помещений"),
    "Vérification de la grille": ("Checking the gate","Проверка ворот"),
    "Retour dans les galeries": ("Returning to the corridors","Возвращение в коридоры"),
    "Sous-bois et clairières": ("Underbrush and clearings","Подлесок и поляны"),
    "Préparation du sous-bois et de la maison": ("Preparing the woods and the house","Подготовка леса и дома"),
    "Mise en place de l’ambiance": ("Preparing the soundscape","Подготовка звуков окружения"),
    "Préparation de la campagne": ("Preparing the campaign","Подготовка игры"),
    "Espace  Continuer": ("Space  Continue","Пробел  Продолжить"),
    "SOUFFLE": ("STAMINA","ВЫНОСЛИВОСТЬ"),
    "Touché ! Éloigne-toi.": ("You’re hit! Get away.","Тебя ранили! Отступай."),
    "CLÉS": ("KEYS","КЛЮЧИ"),
    "Il manque 1 clé": ("1 key missing","Нужен ещё 1 ключ"),
    "Il manque {n} clés": ("{n} keys missing","Нужно ещё {n} ключа"),
    "Pris au piège": ("Caught in a trap","Нога в капкане"),
    "Jambe blessée  ·  Bandage nécessaire": ("Injured leg  ·  Bandage needed","Травма ноги  ·  Нужна повязка"),
    "Jambe soignée": ("Leg treated","Нога перевязана"),
    "Le sol cède !": ("The ground is giving way!","Земля проваливается!"),
    "Générateur en marche  ·  {n} / {total}": ("Generator running  ·  {n} / {total}","Генератор запущен  ·  {n} / {total}"),
    "Maintiens {touche}  ·  Générateur": ("Hold {touche}  ·  Start generator","Удерживай {touche}  ·  Запустить генератор"),
    "Maintiens {touche}  ·  Démarrer le générateur": ("Hold {touche}  ·  Start the generator","Удерживай {touche}  ·  Запустить генератор"),
    "Relais verrouillé  ·  démarre l’autre générateur": ("Relay locked  ·  start the other generator","Реле заблокировано  ·  запусти другой генератор"),
    "Appuie vite sur {touche}  ·  Calibrer le signal": ("Press {touche} quickly  ·  Calibrate signal","Быстро нажимай {touche}  ·  Настроить сигнал"),
    "Calibre le signal  ·  {appuis} / {total}": ("Calibrating signal  ·  {appuis} / {total}","Настройка сигнала  ·  {appuis} / {total}"),
    "Grille ouverte": ("Gate open","Ворота открыты"),
    "Grille hors tension  ·  {n} / {total}": ("Gate has no power  ·  {n} / {total}","Ворота обесточены  ·  {n} / {total}"),
    "À couvert": ("Hidden","Ты в укрытии"),
    "Tu sors du feuillage…": ("Leaving cover…","Выходишь из укрытия…"),
    "Lire le document": ("Read the note","Прочитать записку"),
    "Prendre la clé": ("Take the key","Взять ключ"),
    "Déverrouiller B-04": ("Unlock B-04","Открыть B-04 ключом"),
    "Porte B-04 verrouillée": ("Door B-04 is locked","Дверь B-04 заперта"),
    "Se cacher dans l’armoire": ("Hide in the wardrobe","Спрятаться в шкафу"),
    "Sortir de l’armoire": ("Leave the wardrobe","Выйти из шкафа"),
    "Ouvrir la porte": ("Open the door","Открыть дверь"),
    "Fermer la porte": ("Close the door","Закрыть дверь"),
    "Regarder le dessin": ("Look at the drawing","Посмотреть рисунок"),
    "Agrippé": ("Grappled","Тебя схватили"),
    "Appuie vite et plusieurs fois": ("Press repeatedly and quickly","Нажимай быстро, несколько раз"),
    "{appuis} / {total} appuis": ("{appuis} / {total} presses","Нажатия {appuis} / {total}"),
    "{temps} s": ("{temps} s","{temps} с"),
    "Inventaire": ("Inventory","Инвентарь"),
    "Fabrication": ("Crafting","Изготовление"),
    "Fabriquer": ("Craft","Изготовить"),
    "Fermer": ("Close","Закрыть"),
    "Utiliser un bandage": ("Use a bandage","Наложить повязку"),
    "Haut / Bas  Choisir    Entrée  Fabriquer":
        ("Up / Down  Select    Enter  Craft","Вверх / вниз  Выбрать    Enter  Изготовить"),
    "Un cœur restauré": ("One heart restored","Одно сердце восстановлено"),
    "{objet} fabriqué": ("Crafted {objet}","Готово · {objet}"),
    "Composants manquants": ("Missing materials","Не хватает материалов"),
    "Spray": ("Pepper spray","Перцовый баллончик"),
    "Bouteille": ("Bottle","Бутылка"),
    "Chiffon": ("Rag","Тряпка"),
    "Allumettes": ("Matches","Спички"),
    "Cocktail Molotov": ("Molotov cocktail","Коктейль Молотова"),
    "Bandage antiseptique": ("Antiseptic bandage","Антисептическая повязка"),
    "Clé en fer": ("Iron key","Железный ключ"),
    "Mode de test": ("Test mode","Режим тестирования"),
    "Invincibilité": ("Invincibility","Неуязвимость"),
    "Ignoré par les zombies": ("Zombies ignore you","Зомби тебя игнорируют"),
    "Endurance infinie": ("Unlimited stamina","Бесконечная выносливость"),
    "Vision complète": ("Full visibility","Полная видимость"),
    "Activé": ("On","Вкл."),
    "Désactivé": ("Off","Выкл."),
    "Niveau suivant": ("Next level","Следующий уровень"),
    "Développeurs": ("Developers","Разработчики"),
    "Programmation et conception du jeu": ("Programming and game design","Программирование и дизайн игры"),
    "Conception des niveaux et mécaniques": ("Level and mechanics design","Дизайн уровней и механик"),
    "Interface et systèmes de jeu": ("Interface and gameplay systems","Интерфейс и игровые системы"),
    "Conception sonore et essais": ("Sound design and testing","Звук и тестирование"),
    "Lire le journal": ("Read the newspaper","Прочитать газету"),
    "Le Courrier de la ville": ("The City Herald","Городской вестник"),
    "Faits divers": ("Local news","Происшествия"),
    "Une jeune fille retrouvée morte dans l’ancien hôpital": (
        "Girl found dead in the old hospital",
        "В старой больнице нашли тело девочки",
    ),
    "La police a retrouvé le corps d’une jeune fille dans une chambre de l’ancien hôpital, fermé depuis cinq ans.": (
        "Police found the body of a girl in a room of the old hospital, which closed five years ago.",
        "Полиция обнаружила тело девочки в палате старой больницы, закрытой пять лет назад.",
    ),
    "Son identité n’a pas encore été rendue publique. Une enquête est en cours.": (
        "Her identity has yet to be made public. An investigation is underway.",
        "Личность погибшей пока не раскрывается. Ведётся расследование.",
    ),
    "Cet hôpital, cette fille… mais quel est le lien avec moi…": (
        "That hospital, that girl… but what does it have to do with me…",
        "Эта больница, эта девочка… но как всё это связано со мной…",
    ),
    "Retour à l’hôpital": ("Back to the Hospital","Возвращение в больницу"),
    "Fin provisoire": ("Provisional ending","Предварительная концовка"),
    "La porte B-04 se referme derrière vous.": ("Door B-04 closes behind you.","Дверь B-04 закрывается за тобой."),
    "À suivre.": ("To be continued.","Продолжение следует."),
    "Musique de fin  ·  Dirge for the Planet": (
        "Ending music  ·  Dirge for the Planet","Музыка финала  ·  Dirge for the Planet",
    ),
    "Fin de partie": ("Game over","Игра окончена"),
    "Dans les ténèbres": ("In the dark","Во тьме"),
    "La morsure vous achève.": ("The bite finishes you.","Укус стал смертельным."),
    "Les créatures vous ont rattrapé.": ("The creatures caught you.","Твари тебя настигли."),
    "Espace  Menu principal": ("Space  Main menu","Пробел  Главное меню"),
    "ARCH.": ("ARCH.","АРХ."),
    "SOINS": ("WARD","ПАЛ."),
    "TECH.": ("UTIL.","ТЕХ."),
    "AVIS DE RECHERCHE": ("MISSING PERSON","РОЗЫСК"),
    "19 oct.": ("Oct. 19","19 окт."),
    "18 oct.": ("Oct. 18","18 окт."),
    "POUR PAPA": ("FOR DAD","ДЛЯ ПАПЫ"),
    "Feuillet froissé": ("Crumpled Note","Смятая записка"),
    "Le mot du jardin": ("A Note from the Garden","Записка из сада"),
    "Une lettre pliée": ("A Folded Letter","Сложенное письмо"),
    "Refermer": ("Close","Закрыть"),
    "{touche} ou Échap": ("{touche} or Esc","{touche} или Esc"),
    "Si tu lis ceci, tu as repris connaissance au sous-sol. Il se peut que même ton nom "
    "te soit étranger. Tu as demandé à venir ici de ton plein gré.": (
        "If you’re reading this, you’ve woken up in the basement. You might not even recognise "
        "your own name. You asked to come here of your own free will.",
        "Если ты читаешь это, значит, ты очнулся в подвале. Возможно, даже собственное имя "
        "кажется тебе чужим. Ты сам попросил привезти тебя сюда.",
    ),
    "Tu as quelque chose à accomplir. Commence par gagner l’air libre. La grille du jardin "
    "est hors tension et les deux générateurs sont à l’abri dans des bâtiments.": (
        "You still have something to do. Start by getting outside. The garden gate has no power, "
        "and the two generators are sheltered inside the buildings.",
        "Тебе нужно кое-что сделать. Сначала выберись на улицу. Ворота в саду обесточены. "
        "Оба генератора находятся внутри зданий.",
    ),
    "Fais-les tourner tous les deux. Pour le reste, j’espère que ta mémoire te reviendra.": (
        "Start them both. As for the rest, I hope your memory comes back.",
        "Запусти оба. Надеюсь, остальное ты вспомнишь сам.",
    ),
    "Tu me demandais toujours de te retrouver dehors, près des bâtiments. La personne que "
    "tu cherches s’est réfugiée dans la Maison des Saules, près du vieux puits en pierre.": (
        "You always asked me to meet you outside, near the buildings. The person you’re looking "
        "for took shelter in the Willow House, near the old stone well.",
        "Ты всегда просил встречаться с тобой снаружи, у зданий. Тот, кого ты ищешь, "
        "укрылся в Доме у ив, рядом со старым каменным колодцем.",
    ),
    "Au puits, les traces de terre continuent vers les volets bleus. J’ai aperçu quelqu’un "
    "aller de fenêtre en fenêtre. J’ai préféré ne pas frapper.": (
        "At the well, follow the dirt tracks towards the blue shutters. I saw someone moving "
        "from window to window. I decided against knocking.",
        "От колодца следы на земле ведут к синим ставням. Я видел, как кто-то ходил от окна "
        "к окну. Я решил не стучать.",
    ),
    "Papa,": ("Dad,","Папа,"),
    "Tu m’avais promis de venir me sauver. Ils ont retrouvé la maison. J’ai entendu l’un "
    "d’eux dire qu’ils me ramèneraient sous l’hôpital, derrière la porte bleue B-04.": (
        "You promised you’d come and save me. They found the house. I heard one of them say "
        "they’d take me back under the hospital, behind the blue door marked B-04.",
        "Ты обещал прийти за мной. Они нашли дом. Я слышала, как один из них сказал, что меня "
        "отведут обратно под больницу, за синюю дверь B-04.",
    ),
    "J’ai laissé la clé près de cette lettre. Je me souviens de ta voix, même quand j’ai peur.": (
        "I left the key beside this letter. I remember your voice, even when I’m scared.",
        "Я оставила ключ рядом с письмом. Я помню твой голос, даже когда мне страшно.",
    ),
    "Ta fille": ("Your daughter","Твоя дочь"),
}
