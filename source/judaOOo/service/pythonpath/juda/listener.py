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
