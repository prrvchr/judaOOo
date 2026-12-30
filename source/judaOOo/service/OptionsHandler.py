#!
# -*- coding: utf-8 -*-

"""
╔════════════════════════════════════════════════════════════════════════════════════╗
║                                                                                    ║
║   Copyright (c) 2020-26 https://prrvchr.github.io                                  ║
║                                                                                    ║
║   This Source Code Form is subject to the terms of the Mozilla Public              ║
║   License, v. 2.0. If a copy of the MPL was not distributed with this              ║
║   file, You can obtain one at https://mozilla.org/MPL/2.0/.                        ║
║                                                                                    ║
╚════════════════════════════════════════════════════════════════════════════════════╝
"""

import unohelper

from com.sun.star.awt import XContainerWindowEventHandler

from com.sun.star.lang import XServiceInfo

from juda.options.optionsmanager import OptionsManager

from juda.logger.decorator import log_exception

from juda.logger.helper import getLogger

from juda.configuration import g_defaultlog

# pythonloader looks for a static g_ImplementationHelper variable
g_ImplementationHelper = unohelper.ImplementationHelper()
g_ImplementationName = 'io.github.prrvchr.judaOOo.OptionsHandler'
g_ServiceNames = ('io.github.prrvchr.judaOOo.OptionsHandler', )


class OptionsHandler(unohelper.Base,
                     XServiceInfo,
                     XContainerWindowEventHandler):
    def __init__(self, ctx):
        self._ctx = ctx
        self._manager = None
        self._logger = getLogger(ctx, g_defaultlog)

    # XContainerWindowEventHandler
    @log_exception(10101, default=False)
    def callHandlerMethod(self, window, event, method):
        handled = False
        if method == 'external_event':
            if event == 'initialize':
                self._manager = OptionsManager(self._ctx, window, self._logger)
                handled = True
            elif event == 'back':
                self._manager.loadSetting()
                handled = True
            elif event == 'ok':
                self._manager.saveSetting()
                handled = True
        elif method == 'ShowController':
            self._manager.showController()
            handled = True
        elif method == 'ChangeConnector':
            self._manager.changeConnector()
            handled = True
        elif method == 'EditConnector':
            self._manager.editConnector()
            handled = True
        elif method == 'RemoveConnector':
            self._manager.removeConnector()
            handled = True
        elif method == 'SetConnector':
            self._manager.setConnector()
            handled = True
        elif method == 'SetCatalog':
            self._manager.setCatalog()
            handled = True
        elif method == 'AddConnector':
            self._manager.addConnector()
            handled = True
        return handled

    def getSupportedMethodNames(self):
        return ('external_event',
                'ShowController',
                'ChangeConnector',
                'EditConnector',
                'RemoveConnector',
                'SetConnector',
                'SetCatalog',
                'AddConnector')

    # XServiceInfo
    def supportsService(self, service):
        return g_ImplementationHelper.supportsService(g_ImplementationName, service)

    def getImplementationName(self):
        return g_ImplementationName

    def getSupportedServiceNames(self):
        return g_ImplementationHelper.getSupportedServiceNames(g_ImplementationName)


g_ImplementationHelper.addImplementation(OptionsHandler,                  # UNO object class
                                         g_ImplementationName,            # Implementation name
                                         g_ServiceNames)                  # List of implemented services
