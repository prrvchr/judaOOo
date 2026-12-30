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

from com.sun.star.lang import XEventListener

import traceback


class OptionsListener(unohelper.Base,
                      XEventListener):
    def __init__(self, manager):
        self._manager = manager

# XEventListener
    def disposing(self, event):
        try:
            self._manager.dispose(event.Source)
        except Exception:
            print("OptionsListener.disposing() ERROR: %s" % traceback.format_exc())


class DispatchListener(unohelper.Base,
                       XDispatchResultListener):
    def __init__(self, callback):
        self._callback = callback

    # XDispatchResultListener
    def dispatchFinished(self, notification):
        try:
            self._callback(notification)
        except Exception:
            print("DispatchListener.dispatchFinished() ERROR: %s" % traceback.format_exc())

    def disposing(self, source):
        pass
