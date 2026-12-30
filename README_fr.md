<!--
╔════════════════════════════════════════════════════════════════════════════════════╗
║                                                                                    ║
║   Copyright (c) 2020-27 https://prrvchr.github.io                                  ║
║                                                                                    ║
║   This Source Code Form is subject to the terms of the Mozilla Public              ║
║   License, v. 2.0. If a copy of the MPL was not distributed with this              ║
║   file, You can obtain one at https://mozilla.org/MPL/2.0/.                        ║
║                                                                                    ║
╚════════════════════════════════════════════════════════════════════════════════════╝
-->
# [![judaOOo logo][1]][2] Documentation

**This [document][3] in English.**

# version [0.0.1][4]

## Introduction:

**judaOOo** fait partie d'une [Suite][5] d'extensions [LibreOffice][6] ~~et/ou [OpenOffice][7]~~ permettant de vous offrir des services innovants dans ces suites bureautiques.  
judaOOo vous permet de définir des connecteurs pour diverses bases de données SQL et de présenter l'ensemble de ces connecteurs comme une unique base de données unifiée au sein de LibreOffice Base.  
Bienvenue dans le nouveau monde de l’Accès Unifié aux bases de Données en Java, bienvenue dans l’ère **juda**.

Étant un logiciel libre je vous encourage:
- À dupliquer son [code source][10].
- À apporter des modifications, des corrections, des améliorations.
- D'ouvrir un [dysfonctionnement][11] si nécessaire.
- De [participer aux frais][12] de la [certification CASA][13].

Bref, à participer au développement de cette extension.  
Car c'est ensemble que nous pouvons rendre le Logiciel Libre plus intelligent.

___

## Fonctionnalités:

- **Serveur Trino embarqué**: démarrez, arrêtez et surveillez votre instance Trino locale directement depuis LibreOffice (manuellement ou au démarrage).
- **Requêtes SQL fédérées**: croisez des tables issues de bases de données et formats différents dans une même requête SQL (par exemple une table locale SQLite ou DuckDB avec une table Firebird ou PostgreSQL).
- **17 connecteurs embarqués**:
  - **Embarqués & Locaux**: `duckdb`, `memory`, `sqlite`
  - **Bases relationnelles**: `firebird`, `hsqldb`, `postgresql`, `mysql`, `mariadb`, `oracle`, `sqlserver`
  - **Analytique & Colonnes**: `clickhouse`, `exasol`, `singlestore`
  - **Cloud & Système**: `google-sheets`, `jmx`, `tpcds`, `tpch`
- **Gestion dynamique des catalogues**: ajoutez, modifiez et supprimez vos catalogues Trino depuis **Outils -> Options -> LibreOffice Base -> Serveur juda** avec génération automatique de modèles documentés et validation en temps réel.

___

## Prérequis:

judaOOo est un logiciel écrit en Java.  
Son utilisation nécessite [l'installation et la configuration][20] dans LibreOffice d'un **JRE ou JDK Java 25 ou ultérieur**.  
Je vous recommande [Eclipse Adoptium (Temurin) 25][21] comme source d'installation de Java.

judaOOo nécessite également l'installation de l'extension **[jdbcDriverOOo][22]** (version 1.7.1 ou ultérieure).  
Trino utilisant un dialecte SQL moderne et validant strictement les propriétés de connexion JDBC, le pilote JDBC natif de LibreOffice ne peut pas se connecter au serveur juda ; **jdbcDriverOOo** est indispensable pour assurer la liaison entre LibreOffice Base et judaOOo.

___

## Installation:

1. Installez l'extension **[jdbcDriverOOo][22]** si elle n'est pas déjà présente.
2. Téléchargez le fichier d'extension **[judaOOo.oxt][23]**.
3. Ouvrez LibreOffice et allez dans: **Outils -> Gestionnaire des extensions...**
4. Cliquez sur **Ajouter...**, sélectionnez le fichier `judaOOo.oxt` et suivez les instructions d'installation.
5. Redémarrez LibreOffice après l'installation.

___

## Démarrage rapide:

### 1. Configurer vos connecteurs (Catalogues):
1. Allez dans: **Outils -> Options -> LibreOffice Base -> Serveur juda**.
2. Dans la section **Ajouter un connecteur**, sélectionnez un type dans la liste déroulante (ex: `duckdb`, `postgresql`, `firebird`), saisissez un nom de catalogue et cliquez sur **Ajouter**.
3. Éditez le fichier `.properties` généré dans l'éditeur intégré (décommentez les options souhaitées) et cliquez sur **Enregistrer**.
4. Redémarrez le serveur depuis le contrôleur pour charger le nouveau catalogue.

### 2. Démarrer le serveur juda:
- Ouvrez le **contrôleur du serveur juda** via **Outils -> Options -> LibreOffice Base -> Serveur juda** (ou activez le démarrage automatique au lancement de LibreOffice).
- Cliquez sur **Démarrer** et attendez que l'état du serveur indique qu'il est actif (port par défaut: `8080`).

### 3. Se connecter depuis LibreOffice Base:
1. Ouvrez **LibreOffice Base** et sélectionnez **Se connecter à une base de données existante**.
2. Choisissez le pilote **juda pure Java** fourni par **jdbcDriverOOo** et cliquez sur **Suivant**.
3. Saisissez l'URL de connexion:
   ```text
   //localhost:8080
   ```
4. Une fois connecté, tous vos catalogues configurés apparaissent dans LibreOffice Base et vous pouvez interroger ou joindre des tables issues de bases différentes dans une seule requête SQL:
   ```sql
   SELECT a.*, b.*
   FROM sqlite.main.clients AS a
   JOIN firebird.public.commandes AS b
     ON a.id = b.client_id;
   ```

___

## Configuration avancée:

Le port du serveur (`8080` par défaut) et le démarrage automatique peuvent être configurés dans les paramètres de l'extension, via **Outils -> Options -> LibreOffice Base -> Juda Server**.  
Les options de la JVM (`-Xmx2G` par défaut) ainsi que les paramètres Trino `node.properties` et `config.properties` sont personnalisables dans **Outils -> Options -> LibreOffice -> Avancé -> Configuration avancée** sous la branche `io.github.prrvchr.judaOOo`.

___

## Ce qui a été fait pour la version 0.0.1:

- Version initiale de **judaOOo** embarquant le moteur de requêtes SQL local [juda][24] (fourche de Trino 484).
- Ajout du **contrôleur du serveur juda** permettant de démarrer, arrêter et surveiller le serveur (avec option de démarrage automatique).
- Intégration des **3 connecteurs juda** et **14 connecteurs Trino** (`firebird`, `hsqldb`, `sqlite`, `clickhouse`, `duckdb`, `exasol`, `google-sheets`, `jmx`, `mariadb`, `memory`, `mysql`, `oracle`, `postgresql`, `singlestore`, `sqlserver`, `tpcds`, `tpch`).
- Ajout de la gestion dynamique des catalogues dans **Outils -> Options -> LibreOffice Base -> Serveur juda** avec génération automatique de modèles `.properties`, documentation en ligne extraite des JARs et validation en temps réel.

___

## Licence:

**judaOOo** est un logiciel libre; vous pouvez le redistribuer et/ou le modifier selon les termes de l'une ou l'autre des licences suivantes (à votre choix):

- La [Mozilla Public License version 2.0][30].
- La [GNU Lesser General Public License][31] telle que publiée par la Free Software Foundation, soit la version 3 de la licence, soit (à votre gré) toute version ultérieure.


[1]: </img/juda-logo.svg#collapse>
[2]: <https://prrvchr.github.io/judaOOo/fr/>
[3]: </judaOOo/>
[4]: <#ce-qui-a-%C3%A9t%C3%A9-fait-pour-la-version-001>
[5]: </fr/>
[6]: <https://fr.libreoffice.org/download/telecharger-libreoffice/>
[7]: <https://www.openoffice.org/fr/Telecharger/>
[10]: <https://github.com/prrvchr/judaOOo/>
[11]: <https://github.com/prrvchr/judaOOo/issues/new>
[12]: <https://github.com/sponsors/prrvchr>
[13]: <https://appdefensealliance.dev/casa>
[20]: <https://wiki.documentfoundation.org/Faq/General/InstallJava/fr>
[21]: <https://adoptium.net/fr/temurin/releases?version=25&os=any&arch=any>
[22]: </jdbcDriverOOo/fr/>
[23]: <https://github.com/prrvchr/judaOOo/releases/latest/download/judaOOo.oxt>
[24]: </juda/fr/>
[30]: <https://mozilla.org/MPL/2.0/>
[31]: <https://www.gnu.org/licenses/lgpl-3.0.html>
