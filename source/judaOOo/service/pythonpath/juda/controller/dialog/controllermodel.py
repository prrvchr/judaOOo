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

from com.sun.star.awt import Rectangle

from com.sun.star.juda.ServerState import STOPPED       # noqa
from com.sun.star.juda.ServerState import STARTING      # noqa
from com.sun.star.juda.ServerState import RUNNING       # noqa
from com.sun.star.juda.ServerState import STOPPING      # noqa
from com.sun.star.juda.ServerState import ERROR         # noqa

from ...helper import getJudaServer
from ...helper import getConfigDir

from ...unotool.helper import executeShell
from ...unotool.helper import getConfiguration
from ...unotool.helper import getStringResource
from ...unotool.helper import saveWindowPosSize

from ...config.configuration import g_dialog

from ...configuration import g_identifier


class ControllerModel():
    def __init__(self, ctx):
        self._ctx = ctx
        self._server = None
        self._config = getConfiguration(ctx, g_identifier, True)
        self._url = getConfigDir(ctx)
        self._resolver = getStringResource(ctx, g_identifier, g_dialog, 'Controller')
        self._resources = {'Title': 'Controller.Title',
                           'Button': 'Controller.CommandButton1.Label.%s',
                           STOPPED.value: 'Controller.Label1.Label.0',
                           STARTING.value: 'Controller.Label1.Label.1',
                           RUNNING.value: 'Controller.Label1.Label.2',
                           STOPPING.value: 'Controller.Label1.Label.3',
                           ERROR.value: 'Controller.Label1.Label.4'}

# ControllerModel getter methods
    def getViewData(self):
        return self._getDialogPosSize(), self._getDialogTitle()

    def isServerRunning(self):
        return self._server.isRunning()

    def getServer(self):
        return self._server

    def getServerData(self):
        return self._server.getState(), self._server.getStateCode(), self._server.getStateDetail()

# ControllerModel setter methods
    def initServer(self, listener, auto):
        self._server = getJudaServer(self._ctx)
        self._server.addServerListener(listener)
        if auto and not self._server.isRunning():
            self.startServer()

    def startServer(self):
        self._server.startServer(self._url)

    def stopServer(self):
        self._server.stopServer()

    def disposeServer(self, listener):
        if self._server:
            self._server.removeServerListener(listener)
            self._server = None

    def saveWindowPosSize(self, possize):
        saveWindowPosSize(self._config, possize, 'Controller')

    def openWebUI(self):
        if self._server and self._server.isReady():
            url = self._server.getStateDetail() or f'http://localhost:{self._server.getStateCode()}'
            executeShell(self._ctx, url + '/ui/')

    def getStateData(self, state, code, detail):
        toggle = int(state in (STARTING, RUNNING))
        label = self._getLabelState(state, code, detail)
        return toggle, self._getToggleState(toggle), label, (state == RUNNING)

# ControllerModel private getter methods
    def _getDialogPosSize(self):
        return Rectangle(*self._config.getByHierarchicalName('Controller/PosSize'))

# ControllerModel private setter methods
    def _getDialogTitle(self):
        resource = self._resources.get('Title')
        return self._resolver.resolveString(resource)

    def _getLabelState(self, state, code, detail):
        resource = self._resources.get(state.value)
        return self._resolver.resolveString(resource).format(code=code, detail=detail)

    def _getToggleState(self, state):
        resource = self._resources.get('Button') % state
        return self._resolver.resolveString(resource)
