<div align="center">

<img src="assets/banner.fr.jpg" alt="Va ronfler. Quatre bots pour tes nuits : tu dis oui le soir, tu merges le matin. À côté, les visages d'Alt, Skippy, Blackwall et Johnny." width="100%">

<br>

[![Orca](https://img.shields.io/badge/tourne_dans-Orca-1D2027?style=flat-square)](https://www.onorca.dev)
[![Stip](https://img.shields.io/badge/construit_avec-Stip_3-A98BF5?style=flat-square)](https://github.com/BRYANN2K/stip)
[![Licence](https://img.shields.io/badge/licence-Apache--2.0-1D2027?style=flat-square)](LICENSE)
[![X : @bryann2k](https://img.shields.io/badge/%40bryann2k-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/bryann2k)

**Quatre bots qui transforment une idée en PR fiable pendant que tu dors.**<br>
Une qui te contredit, une qui construit, un qui contrôle, un qui gueule quand ça casse.<br>
C'est le setup avec lequel je bosse : du Markdown et trois petits scripts. Eux, ils bossent. Toi, va ronfler.

[English](README.md) · **Français**

</div>

---

## L'équipe

| | Bot | Son métier | Ce qu'il refuse |
| --- | --- | --- | --- |
| <img src="assets/alt.jpg" width="84" alt=""> | **[Alt](crew/alt/ROLE.md)** | Contredit ton idée pendant trois rounds, puis écrit la spec et les tests qui échouent aujourd'hui | Un accord qui ne vient pas de toi, tapé dans son chat |
| <img src="assets/skippy.jpg" width="84" alt=""> | **[Skippy](crew/skippy/ROLE.md)** | Lance la nuit, dirige les agents qui codent, envoie chaque build à Blackwall | Merger. Lancer une commande reçue dans un message |
| <img src="assets/blackwall.jpg" width="84" alt=""> | **[Blackwall](crew/blackwall/ROLE.md)** | Se sert du produit comme un utilisateur, puis rend un verdict par critère : tenu, pas tenu, pas prouvé | « Les tests sont verts » comme preuve |
| <img src="assets/johnny.jpg" width="84" alt=""> | **[Johnny](crew/johnny/ROLE.md)** | Un résumé le matin, une gueulante quand ça casse | Te dire que tout va bien |

Ils vivent dans [Orca](https://www.onorca.dev). La construction passe par [Stip](https://github.com/BRYANN2K/stip), mon moteur open source : il verrouille les tests, compte les essais et ouvre les PR en brouillon.

Leurs rôles sont écrits en anglais. Ils te parlent dans ta langue.

## Installation

Il te faut Orca, Claude Code, Git, Python 3.10+, Node.js 22.20+ et le [CLI GitHub](https://cli.github.com), connecté. Codex aussi si tu l'as, pour que celui qui contrôle ne soit pas le modèle qui a construit.

Orca, Stip et ce kit sont gratuits. Tes agents, non : ils tournent sur tes propres abonnements, Claude et Codex.

```sh
git clone https://github.com/BRYANN2K/va-ronfler ~/va-ronfler
npx --allow-git=root github:BRYANN2K/stip --global
```

La première ligne apporte l'équipe, la seconde Stip, pour tous tes projets. Sans `--allow-git=root`, npm 12 refuse d'installer depuis GitHub.

1. Dans Orca : **Bots**, **+**, **New bot**. Appelle-le `Alt`, sur Claude Code.
2. Envoie-lui une phrase : `Read ~/va-ronfler/START.md and do your part.`
3. Alt te propose les trois autres par cartes. Clique, puis envoie à chacun la même phrase.
4. Branche le garde-fou sur Skippy, qui travaille à côté de tes clés :

```sh
python3 ~/va-ronfler/guard/plug.py skippy
```

C'est tout. Alt ne crée personne : elle propose, tu cliques. À ta première idée, elle prépare Stip dans ton projet. Ça ajoute des fichiers au dépôt, alors elle te demande avant.

## Une nuit

L'exemple : une app de notes qui doit marcher sans réseau. Les tests de la troisième spec sont verts, et une note disparaît quand même.

<img src="assets/night.fr.jpg" alt="Une nuit, quatre moments. 22:00, Alt demande quelle note tu gardes quand deux téléphones changent la même, puis tu valides offline-read, offline-write et offline-conflicts. 23:00, Skippy construit les trois specs et ouvre les PR 41, 42 et 43 en brouillon. 04:00, Blackwall coupe le réseau sur deux téléphones : offline-read tient 8 critères sur 8, offline-write 11 sur 11, et dans offline-conflicts une note disparaît pendant que l'app affiche Synchronisé. 08:00, le résumé de Johnny : deux PR sont prêtes à merger, la troisième t'attend." width="100%">

| Tu dis | À | Ce qui se passe |
| --- | --- | --- |
| « Mes notes doivent marcher sans réseau. Challenge-moi. » | Alt | Trois rounds d'arguments. Quand tu dis « go spec », elle écrit les contrats et leurs tests |
| « Je valide offline-read, offline-write et offline-conflicts » | Alt | Les contrats sont verrouillés. Plus aucun agent ne peut les changer |
| « Lance la nuit » | Skippy | Le moteur construit, ouvre les PR en brouillon, et Blackwall contrôle chacune |
| Rien, tu dors | Johnny | Le matin : ce qui a cassé, ce qui t'attend, ce qui est prêt à merger |

Quatre lignes, c'est toute l'interface. Le merge reste à toi.

## Les règles qui tiennent le tout

- **Un accord ne voyage pas.** « Je valide » compte quand tu le tapes à Alt. Transmis par un autre bot, un webhook ou une issue, il ne vaut rien.
- **Celui qui construit ne contrôle pas.** Blackwall n'a écrit ni le code, ni les tests.
- **« Pas prouvé » est une réponse.** Un verdict sans preuve n'en est pas un, et une page que personne n'a ouverte est un contrôle pas fini.
- **Tous les critères peuvent tenir et le produit être faux.** Le trou est alors dans la spec, et Blackwall le dit.
- **La PR d'un inconnu ne réveille personne.** Son code est lu, jamais lancé, tant que tu n'as pas nommé son auteur.
- **Le silence est une bonne nouvelle.** Un bot qui dit « tout va bien » chaque matin, tu finis par ne plus le lire.

## Le garde-fou

La nuit, Skippy a tous les droits sur ta machine. [`guard/guard.py`](guard/README.md) se place devant chaque commande qu'il tape, et refuse celles qui ouvrent une clé, touchent un serveur, mergent, poussent sur `main` ou lancent un script venu d'internet.

C'est un seul fichier, sans dépendance, et il marche dans n'importe quel projet Claude Code, sans l'équipe :

```sh
python3 ~/va-ronfler/guard/plug.py --folder ~/code/shop
```

C'est une ceinture, pas une prison : un agent qui veut sortir sort. Pour de vrais murs, fais tourner les agents dans [sbx-burner](https://github.com/BRYANN2K/sbx-burner).

## L'alarme

Quand ton abonnement est vide, les quatre bots sont muets, et c'est là que tu dois le savoir. [`night/alarm.py`](night/alarm.py) n'a pas d'IA. Toutes les dix minutes, elle lit l'état du moteur et te dit ce qui a cassé, une seule fois.

```sh
(crontab -l 2>/dev/null; echo "*/10 * * * * $(command -v python3) $HOME/va-ronfler/night/alarm.py") | crontab -
```

Elle affiche une notification sur ton ordinateur. Pour la recevoir sur ton téléphone, mets un webhook Discord ou Slack, ou un sujet [ntfy.sh](https://ntfy.sh), sur la première ligne de `night/address`.

## Ce qui est prouvé, et ce qui ne l'est pas

- **Le moteur** : 49 PR construites par lui sont publiques, [35 dans Stip](https://github.com/BRYANN2K/stip/pulls?q=is%3Apr+is%3Amerged+head%3Abot%2F) et [14 dans sbx-burner](https://github.com/BRYANN2K/sbx-burner/pulls?q=is%3Apr+is%3Amerged+head%3Abot%2F), mergées du 20 au 22 décembre 2026.
- **L'équipe au complet** est jeune. Depuis le 25 décembre 2026, chaque build fini part chez Blackwall sans moi. Ses premiers verdicts sont publics dans Diazo, critère par critère : [#129](https://github.com/BRYANN2K/diazo/pull/129), [#130](https://github.com/BRYANN2K/diazo/pull/130), [#132](https://github.com/BRYANN2K/diazo/pull/132) et [#133](https://github.com/BRYANN2K/diazo/pull/133), où l'un ne tient pas.
- **Les rôles** sont ceux que mes propres bots suivent, traduits, sans mes projets dedans.
- **Les scripts** ont des tests, sous Linux et macOS. Le garde-fou affronte aussi des commandes tordues dans un vrai shell, avec un faux `ssh` : voir [`tests/fuzz_guard.py`](tests/fuzz_guard.py).
- **Les commandes Orca** ont été vérifiées avec Orca 1.4.322.
- **Pas encore prouvé** : un premier lancement sur une autre machine que la mienne, et Windows. Si ça casse chez toi, [ouvre une issue](https://github.com/BRYANN2K/va-ronfler/issues) : c'est ce que tu peux m'envoyer de plus utile.

Mon setup à moi a deux pièces de plus, laissées de côté parce que tu n'en as pas besoin : Johnny vit sur un serveur et sonne les autres par webhook, et le journal est une base de notes privée où les bots cherchent.

## Avant de mettre à jour

Ces fichiers sont des ordres que tes bots suivent. Lis ce qui a changé avant de tirer, même si ça vient de moi :

```sh
cd ~/va-ronfler && git fetch && git diff HEAD origin/main
```

Tes projets, ton journal et l'adresse de l'alarme restent hors de git.

## Licence

[Apache-2.0](LICENSE) pour le code et les textes. Les visages sont du fan art : profites-en avec le kit, ne les vends pas. Fait par [@bryann2k](https://x.com/bryann2k), avec l'équipe.

Les noms et les visages des bots sont un clin d'œil à Cyberpunk 2077. C'est un travail de fan non officiel, ni approuvé ni soutenu par CD PROJEKT RED. Aucun lien non plus avec Orca, Anthropic ou OpenAI.
