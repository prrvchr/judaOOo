#!
# -*- coding: utf-8 -*-

"""
╔════════════════════════════════════════════════════════════════════════════════════╗
║                                                                                    ║
║   Copyright (c) 2020-27 https://prrvchr.github.io                                  ║
║                                                                                    ║
║   This Source Code Form is subject to the terms of the Mozilla Public              ║
║   License, v. 2.0. If a copy of the MPL was not distributed with this              ║
║   file, You can obtain one at https://mozilla.org/MPL/2.0/.                        ║
║                                                                                    ║
╚════════════════════════════════════════════════════════════════════════════════════╝
"""

import unohelper

from com.sun.star.awt import XContainerWindowEventHandler

from com.sun.star.util import XCloseListener

from ...logger.decorator import log_exception


class ControllerWindowHandler(unohelper.Base,
                              XContainerWindowEventHandler):
    def __init__(self, ctx, manager):
        self._ctx = ctx
        self._manager = manager

    # XContainerWindowEventHandler
    @log_exception(30101, default=False)
    def callHandlerMethod(self, _dialog, event, method):
        handled = False
        if method == 'ToggleServer':
            event.Source.Model.Enabled = False
            self._manager.toggleServer()
            handled = True
        elif method == 'OpenWebUI':
            self._manager.openWebUI()
            handled = True
        elif method == 'CloseController':
            self._manager.closeController()
            handled = True
        return handled

    def getSupportedMethodNames(self):
        return ('ToggleServer',
                'OpenWebUI',
                'CloseController')


class ControllerCloseListener(unohelper.Base,
                              XCloseListener):
    def __init__(self, ctx, manager):
        self._ctx = ctx
        self._manager = manager

    # XCloseListener
    @log_exception(40101)
    def queryClosing(self, event, ownership):
        self._manager.queryClosing(event.Source, ownership)

    @log_exception(40201)
    def notifyClosing(self, event):
        self._manager.notifyClosing(event.Source)

    def disposing(self, _event):
        self._manager = None
