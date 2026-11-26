"""Pages légales de PinGallery.

⚠️ Remplacer les valeurs [À COMPLÉTER] avant toute mise en ligne publique
et faire relire les textes par un juriste.
"""

EDITEUR = {
    "nom": "PinGallery",
    "responsable": "[À COMPLÉTER : nom de l'éditeur / association / société]",
    "adresse": "[À COMPLÉTER : adresse]",
    "email": "[À COMPLÉTER : contact@...]",
    "hebergeur": "[À COMPLÉTER : nom et adresse de l'hébergeur]",
    "cndp": "[À COMPLÉTER : n° de déclaration CNDP]",
    "maj": "26/11/2026",
}

PAGES = {
    "confidentialite": {
        "titre": "Politique de confidentialité",
        "sections": [
            ("Responsable du traitement", f"{EDITEUR['responsable']}, {EDITEUR['adresse']} — {EDITEUR['email']}. Traitement déclaré à la CNDP (loi n° 09-08) : {EDITEUR['cndp']}."),
            ("Données collectées", "Nom d'utilisateur, e-mail, mot de passe (haché), photo de profil, photo de couverture et bio (facultatifs), publications, albums, likes, commentaires, abonnements et notifications."),
            ("Finalités", "Fournir le service (compte, publication et partage d'images, interactions sociales, notifications). Aucune publicité, aucune revente de données."),
            ("Visibilité", "Votre nom d'utilisateur, votre profil, vos publications et vos commentaires sont visibles par les autres utilisateurs."),
            ("Conservation", "Jusqu'à la suppression de votre compte. Toutes vos données sont alors effacées."),
            ("Vos droits", f"Accès, rectification, opposition et suppression. Vous pouvez modifier votre profil ou supprimer définitivement votre compte depuis votre page profil. Contact : {EDITEUR['email']}. Réclamation possible auprès de la CNDP (www.cndp.ma)."),
            ("Mineurs", "Le service est réservé aux personnes âgées de 16 ans et plus."),
        ],
    },
    "conditions": {
        "titre": "Conditions d'utilisation",
        "sections": [
            ("Accès", "L'inscription est réservée aux personnes âgées de 16 ans et plus. Vous êtes responsable de la confidentialité de votre mot de passe."),
            ("Contenus publiés", "Vous ne publiez que des images dont vous êtes l'auteur ou pour lesquelles vous avez les droits, et seulement avec l'accord des personnes reconnaissables sur ces images. Vous accordez à PinGallery le droit de les afficher sur la plateforme."),
            ("Contenus interdits", "Contenus illicites, haineux, violents, à caractère sexuel, portant atteinte à la vie privée ou contrefaisants. Ces contenus peuvent être supprimés et le compte suspendu."),
            ("Signalement", f"Pour signaler un contenu : {EDITEUR['email']}."),
            ("Résiliation", "Vous pouvez supprimer votre compte à tout moment depuis votre profil."),
            ("Droit applicable", "Droit marocain."),
        ],
    },
    "cookies": {
        "titre": "Politique de cookies",
        "sections": [
            ("Cookies utilisés", "sessionid (maintien de la connexion) et csrftoken (sécurité des formulaires). Ces cookies sont strictement nécessaires et ne requièrent pas de consentement."),
            ("Aucun traceur", "PinGallery n'utilise aucun cookie publicitaire ni aucun outil de mesure d'audience."),
            ("Contenus tiers", "Les icônes et polices sont chargées depuis des CDN (Tailwind CDN, Google Fonts, jsDelivr), qui reçoivent votre adresse IP lors du chargement de la page."),
        ],
    },
    "mentions": {
        "titre": "Mentions légales",
        "sections": [
            ("Éditeur", f"{EDITEUR['responsable']} — {EDITEUR['adresse']} — {EDITEUR['email']}."),
            ("Hébergeur", EDITEUR["hebergeur"]),
        ],
    },
}
