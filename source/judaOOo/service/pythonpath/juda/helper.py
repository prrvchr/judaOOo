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

from .unotool.helper import createService
from .unotool.helper import getPathSubstitution
from .unotool.helper import getStringResource

from .jdbcdriver.configuration import g_identifier as jdbc_identifier
from .jdbcdriver.configuration import g_extension as jdbc_extension
from .jdbcdriver.configuration import g_version as jdbc_version

from .config.configuration import g_resource
from .config.configuration import g_sep

from .configuration import g_basename
from .configuration import g_identifier


def getExtensions():
    return {jdbc_identifier: (jdbc_extension, jdbc_version)}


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
        "connection-url": "jdbc:firebird://localhost:3050//chemin/vers/base.fdb",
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


def getJudaServer(ctx):
    return createService(ctx, 'io.github.prrvchr.uno.juda.JudaServer')


def getConfigUrl(ctx):
    return getPathSubstitution(ctx, '$(user)') + g_sep + g_basename


def getConfigDir(ctx):
    return uno.fileUrlToSystemPath(getConfigUrl(ctx))


def getSqliteDbUrl(ctx):
    return getConfigUrl(ctx) + g_sep + 'sqlite' + g_sep + 'juda.db'


def buildPropertiesTemplate(ctx, connector_name: str, connector_meta: dict, overrides: dict = None) -> str:
    lines = [f"connector.name={connector_name}"]
    tpl = DEFAULT_JDBC_TEMPLATES.get(connector_name)
    prefilled_keys = {"connector.name"}

    if tpl:
        url = (overrides or {}).get("connection-url", tpl["connection-url"])
        lines.append(f"connection-url={url}")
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
        resolver = getStringResource(ctx, g_identifier, g_resource, g_basename)
        header = resolver.resolveString(50201)
        lines.append(f"\n# --- {header} ---")
        for prop_key, info in sorted(connector_meta.items()):
            if prop_key in prefilled_keys:
                continue
            desc = info.get("description", "").strip()
            default_val = info.get("default", "")
            if desc:
                lines.append(f"# {desc}")
            lines.append(f"# {prop_key}={default_val}")

    return "\n".join(lines) + "\n"


def getDefaultSqliteProperties(ctx, connector_meta=None):
    overrides = {"connection-url": f"jdbc:sqlite:{getSqliteDbUrl(ctx)}"}
    return buildPropertiesTemplate(ctx, 'sqlite', connector_meta, overrides=overrides)


def validateCatalogProperties(ctx, text: str, **kwargs):
    metadata = kwargs.get('metadata')
    """Validates a Trino/juda catalog .properties file and returns (valid, message, start, end)."""
    offset = 0
    props = {}
    connector_span = (0, 0)
    resolver = getStringResource(ctx, g_identifier, g_resource, g_basename)

    for num, raw in enumerate(text.splitlines(keepends=True), start=1):
        line_no_eol = raw.rstrip('\r\n')
        stripped_full = line_no_eol.lstrip()
        leading_spaces = len(line_no_eol) - len(stripped_full)

        if not stripped_full or stripped_full.startswith('#') or stripped_full.startswith('!'):
            offset += len(raw)
            continue

        start = offset + leading_spaces
        end = offset + len(line_no_eol.rstrip())

        # 1. Vérifier la syntaxe clé=valeur
        if '=' not in stripped_full:
            msg = resolver.resolveString(50101).format(num=num, line=stripped_full)
            return False, msg, start, end

        key_raw, val_raw = stripped_full.split('=', 1)
        key = key_raw.strip()
        val = val_raw.strip()

        if not key:
            msg = resolver.resolveString(50102).format(num=num)
            return False, msg, start, start + 1

        if key == 'connector.name':
            val_offset = start + len(key_raw) + 1 + (len(val_raw) - len(val_raw.lstrip()))
            connector_span = (val_offset, val_offset + len(val))

        props[key] = (val, num, start, end)
        offset += len(raw)

    # 2. Vérifier la présence obligatoire de connector.name
    if 'connector.name' not in props:
        return False, resolver.resolveString(50103), 0, 0

    connector = props['connector.name'][0]
    if not connector:
        return False, resolver.resolveString(50104), *connector_span

    # 3. Vérifier que le connecteur est bien embarqué dans server/plugin
    if metadata:
        if connector not in metadata:
            available = ', '.join(sorted(metadata.keys()))
            msg = resolver.resolveString(50105).format(connector=connector, available=available)
            return False, msg, *connector_span

        # 4. Vérifier les autres propriétés actives contre les métadonnées du connecteur
        known_keys = metadata.get(connector, {})
        if known_keys:
            for key, (val, num, k_start, _k_end) in props.items():
                if key == 'connector.name' or key.startswith('connection-property.'):
                    continue
                if key not in known_keys:
                    msg = resolver.resolveString(50106).format(num=num, key=key, connector=connector)
                    return False, msg, k_start, k_start + len(key)

    return True, '', 0, 0
