#!
# -*- coding: utf-8 -*-

"""
╔════════════════════════════════════════════════════════════════════════════════════╗
║                                                                                    ║
║   Copyright (c) 2020-25 https://prrvchr.github.io                                  ║
║                                                                                    ║
║   Permission is hereby granted, free of charge, to any person obtaining            ║
║   a copy of this software and associated documentation files (the "Software"),     ║
║   to deal in the Software without restriction, including without limitation        ║
║   the rights to use, copy, modify, merge, publish, distribute, sublicense,         ║
║   and/or sell copies of the Software, and to permit persons to whom the Software   ║
║   is furnished to do so, subject to the following conditions:                      ║
║                                                                                    ║
║   The above copyright notice and this permission notice shall be included in       ║
║   all copies or substantial portions of the Software.                              ║
║                                                                                    ║
║   THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,                  ║
║   EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES                  ║
║   OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.        ║
║   IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY             ║
║   CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT,             ║
║   TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE       ║
║   OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.                                    ║
║                                                                                    ║
╚════════════════════════════════════════════════════════════════════════════════════╝
"""

import uno

from .unotool.helper import getPathSubstitution

from .jdbcdriver.configuration import g_identifier
from .jdbcdriver.configuration import g_extension
from .jdbcdriver.configuration import g_version

from .config.configuration import g_sep

from .configuration import g_basename


def getExtensions():
    return {g_identifier: (g_extension, g_version)}


DEFAULT_JDBC_TEMPLATES = {
    # --- Moteurs embarqués / locaux ---
    "sqlite": {
        "connection-url": "jdbc:sqlite:file:///chemin/vers/base.db",
        "connection-user": "SA",
        "connection-password": "",
        "extra": ["sqlite.include-system-tables=true"],
    },
    "duckdb": {
        "connection-url": "jdbc:duckdb:/chemin/vers/base.duckdb",
        "connection-user": "",
        "connection-password": "",
        "extra": [],
    },
    "hsqldb": {
        "connection-url": "jdbc:hsqldb:hsql://localhost:9001/",
        "connection-user": "SA",
        "connection-password": "",
        "extra": ["hsqldb.include-system-tables=true"],
    },
    "firebird": {
        "connection-url": "jdbc:firebird:localhost/3050:/chemin/vers/base.fdb",
        "connection-user": "SYSDBA",
        "connection-password": "masterkey",
        "extra": [
            "firebird.schema-name=PUBLIC",
            "firebird.include-system-tables=true",
        ],
    },

    # --- SGBD Relationnels classiques ---
    "postgresql": {
        "connection-url": "jdbc:postgresql://localhost:5432/postgres",
        "connection-user": "postgres",
        "connection-password": "",
        "extra": [],
    },
    "mysql": {
        "connection-url": "jdbc:mysql://localhost:3306",
        "connection-user": "root",
        "connection-password": "",
        "extra": [],
    },
    "mariadb": {
        "connection-url": "jdbc:mariadb://localhost:3306",
        "connection-user": "root",
        "connection-password": "",
        "extra": [],
    },
    "oracle": {
        "connection-url": "jdbc:oracle:thin:@//localhost:1521/ORCLPDB1",
        "connection-user": "system",
        "connection-password": "",
        "extra": [],
    },
    "sqlserver": {
        "connection-url": "jdbc:sqlserver://localhost:1433;databaseName=master;encrypt=false",
        "connection-user": "sa",
        "connection-password": "",
        "extra": [],
    },

    # --- Bases SQL Analytiques / Colonnes ---
    "clickhouse": {
        "connection-url": "jdbc:clickhouse://localhost:8123/default",
        "connection-user": "default",
        "connection-password": "",
        "extra": [],
    },
    "exasol": {
        "connection-url": "jdbc:exa:localhost:8563",
        "connection-user": "sys",
        "connection-password": "",
        "extra": [],
    },
    "singlestore": {
        "connection-url": "jdbc:singlestore://localhost:3306/db",
        "connection-user": "root",
        "connection-password": "",
        "extra": [],
    },
}


def getConfigUrl(ctx):
    return getPathSubstitution(ctx, '$(user)') + g_sep + g_basename


def getConfigDir(ctx):
    return uno.fileUrlToSystemPath(getConfigUrl(ctx))


def getSqliteDbUrl(ctx):
    return getConfigUrl(ctx) + g_sep + 'sqlite' + g_sep + 'juda.db'


def getDefaultSqliteProperties(ctx, connector_meta=None):
    tpl = DEFAULT_JDBC_TEMPLATES['sqlite'].copy()
    tpl['connection-url'] = f"jdbc:sqlite:{getSqliteDbUrl(ctx)}"

    lines = ["connector.name=sqlite",
             f"connection-url={tpl['connection-url']}",
             f"connection-user={tpl['connection-user']}",
             f"connection-password={tpl['connection-password']}"]
    lines.extend(tpl.get('extra', []))

    if connector_meta:
        prefilled = {"connector.name", "connection-url", "connection-user", "connection-password"}
        prefilled.update(line.split("=", 1)[0].strip() for line in tpl.get('extra', []))
        lines.append("\n# --- Propriétés optionnelles disponibles ---")
        for prop_key, info in sorted(connector_meta.items()):
            if prop_key in prefilled:
                continue
            desc = info.get("description", "").strip()
            default_val = info.get("default", "")
            if desc:
                lines.append(f"# {desc}")
            lines.append(f"# {prop_key}={default_val}")

    return "\n".join(lines) + "\n"


def build_properties_template(connector_name: str, connector_meta: dict) -> str:
    lines = [f"connector.name={connector_name}"]
    tpl = DEFAULT_JDBC_TEMPLATES.get(connector_name)
    prefilled_keys = {"connector.name"}

    if tpl:
        lines.append(f"connection-url={tpl['connection-url']}")
        prefilled_keys.add("connection-url")
        if tpl["connection-user"]:
            lines.append(f"connection-user={tpl['connection-user']}")
            prefilled_keys.add("connection-user")
        if "connection-password" in tpl:
            lines.append(f"connection-password={tpl['connection-password']}")
            prefilled_keys.add("connection-password")
        for extra_line in tpl.get("extra", []):
            lines.append(extra_line)
            prefilled_keys.add(extra_line.split("=", 1)[0].strip())

    # Ajouter en commentaire toutes les autres propriétés découvertes dans le JAR
    if connector_meta:
        lines.append("\n# --- Propriétés optionnelles disponibles ---")
        for prop_key, info in sorted(connector_meta.items()):
            if prop_key in prefilled_keys:
                continue
            desc = info.get("description", "").strip()
            default_val = info.get("default", "")
            if desc:
                lines.append(f"# {desc}")
            lines.append(f"# {prop_key}={default_val}")

    return "\n".join(lines) + "\n"
