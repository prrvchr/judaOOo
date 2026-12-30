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

**Ce [document][3] en français.**

# version [0.0.1][4]

## Introduction:

**judaOOo** is part of a [Suite][5] of [LibreOffice][6] ~~and/or [OpenOffice][7]~~ extensions allowing to offer you innovative services in these office suites.  
judaOOo allows you to define connectors for various SQL databases and present all of these connectors as a single, unified database within LibreOffice Base.  
Welcome to the new world of Java Unified Databases Access; welcome to the **juda** era.

Being free software I encourage you:
- To duplicate its [source code][10].
- To make changes, corrections, improvements.
- To open [issue][11] if needed.
- To [participate in the costs][12] of [CASA certification][13].

In short, to participate in the development of this extension.  
Because it is together that we can make Free Software smarter.

___

## Features:

- **Embedded Trino Server**: Start, stop, and monitor your local Trino instance directly from LibreOffice (manually or automatically at startup).
- **Federated SQL Queries**: Join tables across different databases and file formats in a single SQL query (e.g., joining a local SQLite or DuckDB table with a Firebird or PostgreSQL table).
- **17 Bundled Connectors**:
  - **Embedded & Local**: `duckdb`, `memory`, `sqlite`
  - **Relational Databases**: `firebird`, `hsqldb`, `postgresql`, `mysql`, `mariadb`, `oracle`, `sqlserver`
  - **Analytical & Columnar**: `clickhouse`, `exasol`, `singlestore`
  - **Cloud & System**: `google-sheets`, `jmx`, `tpcds`, `tpch`
- **Dynamic Catalog Management**: Add, edit, and remove Trino catalogs from **Tools -> Options -> LibreOffice Base -> juda server** with auto-generated configuration templates, inline property documentation, and real-time syntax/property validation.

___

## Requirement:

judaOOo is a software written in Java.  
Its use requires the [installation and configuration][20] in LibreOffice of a **Java JRE or JDK version 25 or later**.  
I recommend [Eclipse Adoptium (Temurin) 25][21] as your Java installation source.

judaOOo also requires the installation of the **[jdbcDriverOOo][22]** extension (version 1.7.1 or later).  
Because Trino uses a modern SQL dialect and strictly validates JDBC connection properties, LibreOffice's built-in JDBC driver cannot connect to the juda server; **jdbcDriverOOo** is mandatory to bridge LibreOffice Base and judaOOo.

___

## Installation:

1. Install the **[jdbcDriverOOo][22]** extension if it is not already installed.
2. Download the **[judaOOo.oxt][23]** extension file.
3. Open LibreOffice and go to: **Tools -> Extension Manager...**
4. Click **Add...**, select the `judaOOo.oxt` file, and follow the installation instructions.
5. Restart LibreOffice after installation.

___

## Quick Start:

### 1. Configure Your Connectors (Catalogs):
1. Go to: **Tools -> Options -> LibreOffice Base -> juda server**.
2. In the **Add a connector** section, select a connector type from the dropdown list (e.g., `duckdb`, `postgresql`, `firebird`), enter a catalog name, and click **Add**.
3. Edit the generated `.properties` file in the built-in editor (uncomment any optional properties you need) and click **Save**.
4. Restart the server from the controller to load the new catalog.

### 2. Start the juda Server:
- Open the **juda server controller** via **Tools -> Options -> LibreOffice Base -> juda server** (or enable automatic startup at LibreOffice launch).
- Click **Start** and wait until the server status indicates that it is running (default port: `8080`).

### 3. Connect from LibreOffice Base:
1. Open **LibreOffice Base** and select **Connect to an existing database**.
2. Choose the **juda pur Java** driver provided by **jdbcDriverOOo** and click **Next**.
3. Enter the connection URL:
   ```text
   //localhost:8080
   ```
4. Once connected, all your configured catalogs appear as top-level catalogs inside LibreOffice Base, allowing you to query and join tables across different databases in a single SQL statement:
   ```sql
   SELECT a.*, b.*
   FROM sqlite.main.customers AS a
   JOIN firebird.public.orders AS b
     ON a.id = b.customer_id;
   ```

___

## Advanced Configuration:

The server port (`8080` by default) and automatic startup can be configured in the extension settings, via **Tools -> Options -> LibreOffice Base -> juda server**.  
The JVM options (default `-Xmx2G`), and Trino `node.properties` / `config.properties` settings can be customized in **Tools -> Options -> LibreOffice -> Advanced -> Open Expert Configuration** under `io.github.prrvchr.judaOOo`.

___

## What was done for version 0.0.1:

- Initial release of **judaOOo** embedding a local [juda][24] (fork of Trino 484) query engine.
- Added the **juda server controller** for starting, stopping, and monitoring the server (with optional automatic startup).
- Bundled **3 juda connectors** and **14 Trino connectors** (`firebird`, `hsqldb`, `sqlite`, `clickhouse`, `duckdb`, `exasol`, `google-sheets`, `jmx`, `mariadb`, `memory`, `mysql`, `oracle`, `postgresql`, `singlestore`, `sqlserver`, `tpcds`, `tpch`).
- Added dynamic catalog management in **Tools -> Options -> LibreOffice Base -> juda server** with automatic `.properties` template generation, inline property documentation extracted from plugin JARs, and real-time validation.

___

## License:

**judaOOo** is free software; you can redistribute it and/or modify it under the terms of either (at your option):

- The [Mozilla Public License version 2.0][30].
- The GNU [Lesser General Public License][31] as published by the Free Software Foundation, either version 3 of the License, or (at your option) any later version.


[1]: </img/juda-logo.svg#collapse>
[2]: <https://prrvchr.github.io/judaOOo/>
[3]: </judaOOo/fr/>
[4]: <#what-was-done-for-version-001>
[5]: </>
[6]: <https://www.libreoffice.org/download/download-libreoffice/>
[7]: <https://www.openoffice.org/download/index.html>
[10]: <https://github.com/prrvchr/judaOOo/>
[11]: <https://github.com/prrvchr/judaOOo/issues/new>
[12]: <https://github.com/sponsors/prrvchr>
[13]: <https://appdefensealliance.dev/casa>
[20]: <https://wiki.documentfoundation.org/Faq/General/InstallJava>
[21]: <https://adoptium.net/temurin/releases?version=25&os=any&arch=any>
[22]: </jdbcDriverOOo/>
[23]: <https://github.com/prrvchr/judaOOo/releases/latest/download/judaOOo.oxt>
[24]: </juda/>
[30]: <https://mozilla.org/MPL/2.0/>
[31]: <https://www.gnu.org/licenses/lgpl-3.0.html>
