# Audit légal — 20 points (26/11/2026)

PinGallery est un réseau social d'images, sans vente. Les points liés au commerce (frais, remboursement) ne s'appliquent pas.

| # | Point | Statut | Détail |
|---|-------|--------|--------|
| 1 | Politique de confidentialité | ✅ corrigé | `/legal/confidentialite/`. Remplir les `[À COMPLÉTER]` dans `accounts/legal.py`. |
| 2 | Dark patterns | ✅ | Aucun détecté. |
| 3 | Frais cachés | — N/A | Pas de paiement. |
| 4 | Faux avis | ✅ | Aucun. |
| 5 | Politique de cookies | ✅ corrigé | `/legal/cookies/`. |
| 6 | Bandeau cookies | ✅ N/A | Seulement `sessionid` et `csrftoken` (strictement nécessaires) : pas de bandeau obligatoire. Si tu ajoutes de l'analytics, il faudra un bandeau. |
| 7 | Allégations non prouvées | ✅ | Aucune. |
| 8 | CGU | ✅ corrigé | `/legal/conditions/` : droits sur les images publiées, contenus interdits, signalement. |
| 9 | Remboursement | — N/A | |
| 10 | SDK tiers | ⚠️ | `cdn.tailwindcss.com` (non prévu pour la production), Google Fonts et jsDelivr reçoivent l'IP des visiteurs. **À faire** : compiler Tailwind et héberger les polices localement. |
| 11 | Alt text | ✅ corrigé | Avatars, couvertures et aperçus. |
| 12 | Consentement formulaires | ✅ corrigé | Case obligatoire à l'inscription (16+ / CGU / confidentialité), vérifiée côté serveur (`RegisterForm.consentement`). |
| 13 | Données inutiles | ❌ | `db.sqlite3` (3 comptes : e-mails et hashes de mots de passe), `media/` (photos WhatsApp de personnes réelles) et `datadump.json` sont **commités dans un repo public**, alors que `.gitignore` les exclut. **À faire toi-même** : faire une sauvegarde locale, puis `git rm -r --cached db.sqlite3 media datadump.json` et purger l'historique (BFG). Je ne l'ai pas fait parce que ça effacerait ces fichiers chez toi au prochain pull. |
| 14 | Contraste | ⚠️ | Beaucoup de `text-gray-400` sur fond blanc (≈ 2.8:1). Remplacer par `text-gray-600` ou plus foncé. Les nouveaux textes sont conformes. |
| 15 | Âge | ✅ corrigé | 16+ déclaré à l'inscription. |
| 16 | Navigation clavier | ⚠️ | Les nouveaux liens et formulaires sont accessibles au clavier. Les images ouvertes via `onclick` sur `<img>` ne le sont pas : les mettre dans des `<button>`. |
| 17 | Coordonnées éditeur | ✅ corrigé | `/legal/mentions/` + footer sur toutes les pages. |
| 18 | Désabonnement | — N/A | Pas d'e-mails marketing. |
| 19 | Licences | ⚠️ | Les images uploadées relèvent de la responsabilité des utilisateurs (clause ajoutée aux CGU). Vérifier `images.zip` et `temp_images/`. |
| 20 | Suppression des données | ✅ corrigé | Profil → Modifier → « Supprimer mon compte » (confirmation par nom d'utilisateur). Suppression en cascade + fichiers avatar/couverture. |

**Sécurité (hors légal, mais urgent)** : `SECRET_KEY` est en dur dans `settings.py`, `DEBUG = True`, et le mot de passe admin `admin123` est en clair dans `create_admin.py` dans un repo public. Il faut les passer en variables d'environnement.
