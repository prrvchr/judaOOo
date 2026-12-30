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

from com.sun.star.frame import XDispatchResultListener

from com.sun.star.frame import XTerminateListener

from com.sun.star.util import XCloseListener

from com.sun.star.juda import XJudaListener  # noqa

import traceback


class TerminateListener(unohelper.Base,
                        XTerminateListener):
    def __init__(self, manager):
        self._manager = manager

# XTerminateListener
    def queryTermination(self, event):
        if self._manager:
            self._manager.queryTermination(event.Source)

    def notifyTermination(self, event):
        if self._manager:
            self._manager.notifyTermination(event.Source)

    def disposing(self, _source):
        self._manager = None


class DispatchListener(unohelper.Base,
                       XDispatchResultListener):
    def __init__(self, manager):
        self._manager = manager

    # XDispatchResultListener
    def dispatchFinished(self, notification):
        try:
            if self._manager:
                self._manager.dispatchFinished(notification)
        except Exception:
            print("DispatchListener.dispatchFinished() ERROR: %s" % traceback.format_exc())

    def disposing(self, _source):
        self._manager = None


class CloseListener(unohelper.Base,
                    XCloseListener):
    def __init__(self, manager):
        self._manager = manager

    # XCloseListener
    def queryClosing(self, event, ownership):
        if self._manager:
            self._manager.queryClosing(event.Source, ownership)

    def notifyClosing(self, event):
        pass

    def disposing(self, _event):
        self._manager = None


class JudaListener(unohelper.Base,
                   XJudaListener):
    def __init__(self, manager):
        self._manager = manager

    # XJudaListener
    def onStateChanged(self, state, code, detail):
        if self._manager:
            self._manager.onStateChanged(state, code, detail)

    def disposing(self, _event):
        self._manager = None
