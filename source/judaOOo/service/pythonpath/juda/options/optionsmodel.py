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

from ..config.configuration import State

from ..helper import getConfigDir
from ..helper import getConfigUrl
from ..helper import getJudaServer
from ..helper import buildPropertiesTemplate

from ..unotool.helper import deregisterStartupJob
from ..unotool.helper import getConfiguration
from ..unotool.helper import hasStartupJob
from ..unotool.helper import registerStartupJob

from ..config.configuration import g_ctrljob
from ..config.configuration import g_sep

from ..configuration import g_identifier

import os
import re
import json
import traceback

CATALOG_PATTERN = re.compile(r'^[a-zA-Z0-9_-]+$')


class OptionsModel():
    def __init__(self, ctx):
        self._ctx = ctx
        self._config = getConfiguration(ctx, g_identifier, True)
        self._metadata = {}

    @property
    def _port(self):
        return self._config.getByHierarchicalName('Server/Port')

    @_port.setter
    def _port(self, port):
        self._config.getByName('Server').replaceByName('Port', port)

    @property
    def _start(self):
        return hasStartupJob(self._ctx, g_ctrljob)

    @_start.setter
    def _start(self, enabled):
        if enabled:
            registerStartupJob(self._ctx, g_ctrljob)
        else:
            deregisterStartupJob(self._ctx, g_ctrljob)

    def getConfig(self):
        return self._config

    def getInitData(self, state, restart):
        return self._start, self._port, *self.getRefreshData(state, restart)

    def getRefreshData(self, state, restart):
        code = State.RESTART if state.code == State.OK and restart else state.code
        return state.getMessageUrl(self._ctx, code)

    def saveSetting(self, start, port):
        if start != self._start:
            self._start = start
        if port != self._port:
            self._port = port
        if self._config.hasPendingChanges():
            self._config.commitChanges()
            return True
        return False

    def loadConnectorsMetadata(self):
        if self._metadata:
            return self._metadata
        try:
            server = getJudaServer(self._ctx)
            raw = server.getConnectorsMetadata()
            data = json.loads(raw) if raw else {}
            if 'error' not in data:
                self._metadata = data
        except Exception:
            print("loadConnectorsMetadata() ERROR: %s" % traceback.format_exc())
        return self._metadata

    def getAvailableConnectors(self):
        return sorted(self.loadConnectorsMetadata().keys())

    def getCatalogsDir(self):
        return os.path.join(getConfigDir(self._ctx), 'catalog')

    def getCatalogsUrl(self):
        return f"{getConfigUrl(self._ctx)}{g_sep}catalog"

    def getConfiguredCatalogs(self):
        catalog_dir = self.getCatalogsDir()
        if not os.path.isdir(catalog_dir):
            return []
        return sorted(
            os.path.splitext(name)[0]
            for name in os.listdir(catalog_dir)
            if name.endswith('.properties') and os.path.isfile(os.path.join(catalog_dir, name))
        )

    def getCatalogUrl(self, catalog: str) -> str:
        return f"{self.getCatalogsUrl()}{g_sep}{catalog}.properties"

    def getCatalogPath(self, catalog: str) -> str:
        return os.path.join(self.getCatalogsDir(), f"{catalog}.properties")

    def isValidCatalogName(self, catalog: str) -> bool:
        return bool(catalog and CATALOG_PATTERN.match(catalog) and catalog not in self.getConfiguredCatalogs())

    def createCatalog(self, connector: str, catalog: str) -> str:
        config_dir = getConfigDir(self._ctx)
        os.makedirs(config_dir, exist_ok=True)
        os.makedirs(self.getCatalogsDir(), exist_ok=True)
        meta = self.loadConnectorsMetadata().get(connector, {})
        content = buildPropertiesTemplate(self._ctx, connector, meta)
        path = self.getCatalogPath(catalog)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        return self.getCatalogUrl(catalog)

    def removeCatalog(self, catalog: str) -> bool:
        path = self.getCatalogPath(catalog)
        if os.path.isfile(path):
            os.remove(path)
            return True
        return False

    def validateCatalogContent(self, content: str) -> tuple[bool, str]:
        meta = self.loadConnectorsMetadata()
        props = {}
        for line_num, raw_line in enumerate(content.splitlines(), start=1):
            line = raw_line.strip()
            if not line or line.startswith('#') or line.startswith('!'):
                continue
            if '=' not in line:
                return False, f"Ligne {line_num} invalide (clé=valeur attendu) : {line}"
            key, val = line.split('=', 1)
            props[key.strip()] = val.strip()

        connector = props.get('connector.name')
        if not connector:
            return False, "La propriété 'connector.name' est obligatoire."
        if meta and connector not in meta:
            return False, f"Connecteur '{connector}' non disponible dans cette extension."
        return True, ''
