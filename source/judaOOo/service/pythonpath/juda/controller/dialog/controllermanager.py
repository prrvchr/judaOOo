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

from com.sun.star.juda.ServerState import STOPPED       # noqa
from com.sun.star.juda.ServerState import STARTING      # noqa
from com.sun.star.juda.ServerState import RUNNING       # noqa
from com.sun.star.juda.ServerState import STOPPING      # noqa
from com.sun.star.juda.ServerState import ERROR         # noqa

from .controllermodel import ControllerModel

from .controllerview import ControllerView

from .controllerhandler import ControllerCloseListener

from .controllerhandler import ControllerWindowHandler

from ...listener import JudaListener

from ...unotool.jobmanager import JobManager

from ...setup.setupcheck import SetupCheck

from ...setup.dialog.setupmanager import SetupManager

from ...helper import getExtensions

from ...logger.helper import getLogger

from ...jdbcdriver.configuration import g_script

from ...configuration import g_defaultlog
from ...configuration import g_extension
from ...configuration import g_java

import traceback


class ControllerManager(JobManager):
    def __init__(self, ctx, job, dispatch=None, **_kwargs):
        super().__init__(ctx)
        self._job = job
        self._dispatch = dispatch
        self._model = ControllerModel(ctx)
        self._init = True
        self._closing = False
        self._disabled = False
        self._serverlistener = None
        self._closelistener = ControllerCloseListener(ctx, self)
        self._view = ControllerView(ctx, ControllerWindowHandler(ctx, self), self._closelistener, *self._model.getViewData())
        self._logger = getLogger(ctx, g_defaultlog)
        self._java = g_extension, g_java, g_script
        self._extensions = getExtensions()
        self._check = SetupCheck(ctx, self.notify, java=self._java, python=True, extensions=self._extensions)
        self._check.start()

    def notify(self, state):
        try:
            if not state.runnable:
                parent = self._view.getWindow()
                setup = SetupManager(self._ctx, self._job, java=self._java, python=True, extensions=self._extensions, parent=parent, state=state)
                if not setup.isRunnable():
                    setup.dispose()
                    self._closing = True
                    self._close()
                    return
                setup.dispose()
            if not self._closing:
                self._serverlistener = JudaListener(self)
                self._model.initServer(self._serverlistener)
                toggle, label, status, enabled = self._model.getStateData(*self._model.getServerData())
                self._view.setToggleState(toggle, label, status)
                self._view.enableButtons(True)
                self._view.enableWebUI(enabled)
        except Exception:
            print("ControllerManager.notify() ERROR: %s" % traceback.format_exc())

# XCloseListener
    def queryClosing(self, _source, ownership):
        print("ControllerManager.queryClosing() ownership: %s" % ownership)
        self._shutDown()
        self._dispose()

    def notifyClosing(self, source):
        print("ControllerManager.notifyClosing() *******************************************")
        source.removeCloseListener(self._closelistener)
        self._view.dispose()

# ManagerJob methods
    def wakeUp(self):
        self._view.toFront()

    def terminate(self, _desktop):
        print("ControllerManager.terminate()")
        self._shutDown()
        self._close()

# XJudaListener
    def onStateChanged(self, state, code, detail):
        try:
            print("ControllerManager.onStateChanged() state: %s" % state.value)
            if self._closing:
                return
            toggle, label, status, enabled = self._model.getStateData(state, code, detail)
            self._view.setToggleState(toggle, label, status)
            self._view.enableToggle(state not in (STARTING, STOPPING))
            self._view.enableWebUI(enabled)
        except Exception:
            print("ControllerManager.onStateChanged() ERROR: %s" % traceback.format_exc())

    def toggleServer(self):
        if self._closing:
            return
        if self._model.getServer().isRunning():
            self._model.stopServer()
        else:
            self._model.startServer()
        self._view.enableToggle(True)

    def openWebUI(self):
        if not self._closing:
            self._model.openWebUI()

    def closeController(self):
        self._shutDown()
        self._close()

    def _shutDown(self):
        if self._closing:
            return
        self._closing = True
        self._view.enableButtons(False)
        if self._model.getServer() and self._model.getServer().isRunning():
            self._model.stopServer()

    def _close(self):
        self._view.close()

    def _dispose(self):
        self._model.saveWindowPosSize(self._view.getWindowPosSize())
        self._model.disposeServer(self._serverlistener)
        if self._job:
            self._job.removeManager()
            self._job = None
