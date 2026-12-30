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

from com.sun.star.awt import Size

from ..unotool.layout import Layout

from ..unotool.listener import LinkListener

from ..unotool.sublayout import SubLayout


class OptionsView():
    def __init__(self, ctx, window):
        self._window = window
        self._link = LinkListener(ctx, self._getLabel())
        self._layout = SubLayout(Layout(window, size=Size(279, 270), **self._getLayouts()))
        window.addWindowListener(self._layout)

# OptionsView getter methods
    def getLayout(self):
        return self._layout

    def getLogger(self):
        return self._getLogger()

    def getSetup(self):
        return self._getSetup()

    def getWindow(self):
        return self._window

    def getData(self):
        return bool(self._getAutoStart().State), int(self._getServerPort().Value)

    def getSelectedConfiguredCatalog(self) -> str:
        return self._getConfiguredCatalogs().getSelectedItem()

    def getSelectedAvailableConnector(self) -> str:
        return self._getAvailableConnectors().getSelectedItem()

    def getCatalogName(self) -> str:
        return self._getCatalogField().Text.strip()

# OptionsView setter methods
    def dispose(self):
        if self._layout:
            self._layout.dispose()
            self._layout = None
        if self._link:
            self._link.dispose()
            self._link = None

    def initView(self, start, port, text, url):
        self._getAutoStart().State = int(start)
        self._getServerPort().Value = port
        self.refreshView(text, url)

    def refreshView(self, text, url):
        self._setLabel(text, url)

    def initCatalogs(self, configured: list, available: list):
        self.refreshConfiguredCatalogs(configured)
        ctrl = self._getAvailableConnectors()
        ctrl.removeItems(0, ctrl.ItemCount)
        if available:
            ctrl.addItems(tuple(available), 0)
            ctrl.selectItemPos(0, True)
            self.setCatalogName(available[0])
        self.updateAddButton(bool(available))

    def refreshConfiguredCatalogs(self, configured: list, select: str = None):
        ctrl = self._getConfiguredCatalogs()
        ctrl.removeItems(0, ctrl.ItemCount)
        if configured:
            ctrl.addItems(tuple(configured), 0)
            target = select if (select and select in configured) else configured[0]
            ctrl.selectItem(target, True)
        self.updateConfiguredButtons(bool(configured))

    def setCatalogName(self, name: str):
        self._getCatalogField().Text = name

    def updateConfiguredButtons(self, has_selection: bool):
        self._getEditButton().Enable = has_selection
        self._getRemoveButton().Enable = has_selection

    def updateAddButton(self, enabled: bool):
        self._getAddButton().Enable = enabled

# OptionsView private methods
    def _getLayouts(self):
        return {'horizontals': self._getHorizontals(),
                'columns': self._getColumns(),
                'rows': self._getRows(),
                'tops': self._getTops()}

    def _getHorizontals(self):
        yield self._getLogger()
        yield self._getSetup()
        for index in (1, 2):
            yield self._getFixedLine(index)
        yield self._getConfiguredCatalogs()
        yield self._getLabel()

    def _getColumns(self):
        yield self._getAvailableConnectors(), self._getCatalogField(), False

    def _getRows(self):
        yield self._getAutoStart(), self._getController()

    def _getTops(self):
        yield self._getEditButton()
        yield self._getRemoveButton()
        yield self._getAddButton()

    def _setLabel(self, label, url):
        self._getLabel().Model.Label = label
        self._link.setUrl(url)

# OptionsView private control methods
    def _getLogger(self):
        return self._window.getControl('FrameControl1')

    def _getSetup(self):
        return self._window.getControl('FrameControl2')

    def _getFixedLine(self, index):
        return self._window.getControl(f'FixedLine{index}')

    def _getServerPort(self):
        return self._window.getControl('NumericField1')

    def _getAutoStart(self):
        return self._window.getControl('CheckBox1')

    def _getController(self):
        return self._window.getControl('CommandButton1')

    def _getConfiguredCatalogs(self):
        return self._window.getControl('ListBox1')

    def _getEditButton(self):
        return self._window.getControl('CommandButton2')

    def _getRemoveButton(self):
        return self._window.getControl('CommandButton3')

    def _getAvailableConnectors(self):
        return self._window.getControl('ListBox2')

    def _getCatalogField(self):
        return self._window.getControl('TextField1')

    def _getAddButton(self):
        return self._window.getControl('CommandButton4')

    def _getLabel(self):
        return self._window.getControl('Label4')
