# "Files to send" pane: a folder tree and/or loose files picked from several places.
# Files are sent in tick order. Loose files are packed into their own folder on the target.

import os

from PyQt5.QtCore import Qt, QTimer, pyqtSignal
from PyQt5.QtWidgets import (QFileDialog, QHBoxLayout, QLabel, QLineEdit, QMenu, QPushButton, QStyle,
                             QTreeWidget, QTreeWidgetItem, QTreeWidgetItemIterator)

from ..core.files import FileUtils
from .widgets import Card, muted_label

# Real file path
PATH_ROLE = Qt.UserRole
# Display text (without the order number)
LABEL_ROLE = Qt.UserRole + 1
# Selection key: a loose file has a different key from the same file in the folder tree
KEY_ROLE = Qt.UserRole + 2
LOOSE_PREFIX = "loose:"
# Folder name for loose files on the target
LOOSE_DIR_PATTERN = "GoHo_%Y%m%d_%H%M"


def unique_names(paths):
    # Unique file names: a.txt, a (2).txt, ...
    used, out = set(), []
    for p in paths:
        base = os.path.basename(p)
        stem, ext = os.path.splitext(base)
        name, k = base, 2
        while name.lower() in used:
            name, k = "%s (%d)%s" % (stem, k, ext), k + 1
        used.add(name.lower())
        out.append(name)
    return out


class FileTreePanel(Card):
    # A file was clicked: preview it
    fileActivated = pyqtSignal(str)
    selectionChanged = pyqtSignal()

    def __init__(self, tr, parent=None):
        super().__init__(parent)
        self.tr = tr
        self.folder = ""
        # Loose files (absolute paths), in the order they were added
        self.loose = []
        self.selected_order = []
        self._loose_group = None
        self._refresh_pending = False
        self._dir_icon = self.style().standardIcon(QStyle.SP_DirIcon)
        self._file_icon = self.style().standardIcon(QStyle.SP_FileIcon)
        self._open_icon = self.style().standardIcon(QStyle.SP_DialogOpenButton)
        self.setAcceptDrops(True)

        row = QHBoxLayout()
        self.open_button = QPushButton(self._dir_icon, "")
        self.open_button.setObjectName("openButton")
        self.open_button.setMinimumWidth(118)
        self.open_menu = QMenu(self)
        self.act_folder = self.open_menu.addAction(self._dir_icon, "", self.browse_folder)
        self.act_files = self.open_menu.addAction(self._open_icon, "", self.browse_files)
        self.open_button.setMenu(self.open_menu)
        row.addWidget(self.open_button)
        self.name_filter = QLineEdit()
        self.name_filter.setClearButtonEnabled(True)
        self.name_filter.editingFinished.connect(self.reload)
        row.addWidget(self.name_filter, 1)
        self.body().addLayout(row)

        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.setAlternatingRowColors(True)
        self.tree.itemChanged.connect(self._on_item_changed)
        self.tree.currentItemChanged.connect(self._on_current_changed)
        self.body().addWidget(self.tree, 1)

        foot = QHBoxLayout()
        self.count_label = QLabel()
        self.count_label.setObjectName("muted")
        foot.addWidget(self.count_label, 1)
        self.clear_button = QPushButton()
        self.clear_button.clicked.connect(self.clear_selection)
        foot.addWidget(self.clear_button)
        self.clear_all_button = QPushButton()
        self.clear_all_button.clicked.connect(self.clear_all)
        foot.addWidget(self.clear_all_button)
        self.body().addLayout(foot)

        self.hint = muted_label()
        self.body().addWidget(self.hint)
        self.retranslate()

    # Language
    def retranslate(self):
        tr = self.tr
        self.title.setText(tr("folder_title"))
        self.open_button.setText("  " + tr("open"))
        self.act_folder.setText(tr("open_folder"))
        self.act_files.setText(tr("open_files"))
        self.name_filter.setPlaceholderText(tr("filter_ph"))
        self.clear_button.setText(tr("clear_selection"))
        self.clear_all_button.setText(tr("clear_all"))
        self.hint.setText(tr("folder_hint"))
        self.tree.setToolTip(tr("folder_hint"))
        if self._loose_group is not None:
            self._loose_group.setText(0, self._loose_label())
        self._update_count()

    def _loose_label(self):
        return self.tr("loose_group")

    # Loading
    def browse_folder(self):
        folder = QFileDialog.getExistingDirectory(self, self.tr("open_folder"), self.folder)
        if folder:
            self.set_folder(folder)

    def browse_files(self):
        start = os.path.dirname(self.loose[-1]) if self.loose else self.folder
        paths, _ = QFileDialog.getOpenFileNames(self, self.tr("open_files"), start, "All Files (*)")
        if paths:
            self.add_files(paths)

    def set_folder(self, folder):
        self.folder = folder
        self.reload()

    def add_files(self, paths):
        # Adds loose files (from any folder) and ticks them.
        new = []
        for p in paths:
            p = os.path.normpath(os.path.abspath(p))
            if os.path.isfile(p) and p not in self.loose:
                self.loose.append(p)
                new.append(p)
        self.reload(extra_checked=[LOOSE_PREFIX + p for p in new])

    def clear_all(self):
        self.folder = ""
        self.loose = []
        self.reload()

    def reload(self, extra_checked=()):
        keep = list(self.selected_order) + [p for p in extra_checked if p not in self.selected_order]
        match = FileUtils.name_filter(self.name_filter.text())
        self.tree.blockSignals(True)
        self.tree.clear()
        self._loose_group = None
        if self.folder and os.path.isdir(self.folder):
            self._add_dir(self.tree.invisibleRootItem(), self.folder, match)
        if self.loose:
            group = QTreeWidgetItem([self._loose_label()])
            group.setIcon(0, self._open_icon)
            group.setData(0, PATH_ROLE, None)
            group.setFlags(group.flags() | Qt.ItemIsUserCheckable | Qt.ItemIsAutoTristate)
            group.setCheckState(0, Qt.Unchecked)
            self.tree.addTopLevelItem(group)
            # Loose files were picked by hand: no filtering
            for p in self.loose:
                group.addChild(self._file_item(p, "%s   —   %s" % (os.path.basename(p), os.path.dirname(p)),
                                               LOOSE_PREFIX + p))
            self._loose_group = group
        self.tree.expandAll()
        # Re-tick the files that are still visible, in the old order
        self.selected_order = []
        visible = {it.data(0, KEY_ROLE): it for it in self.file_items()}
        for p in keep:
            if p in visible:
                visible[p].setCheckState(0, Qt.Checked)
                self.selected_order.append(p)
        self.tree.blockSignals(False)
        self.hint.setVisible(self.tree.topLevelItemCount() == 0)
        self._refresh_labels()

    def _file_item(self, path, label, key=None):
        item = QTreeWidgetItem([label])
        item.setIcon(0, self._file_icon)
        item.setData(0, PATH_ROLE, path)
        item.setData(0, LABEL_ROLE, label)
        item.setData(0, KEY_ROLE, key or path)
        item.setToolTip(0, path)
        item.setFlags((item.flags() | Qt.ItemIsUserCheckable) & ~Qt.ItemIsAutoTristate)
        item.setCheckState(0, Qt.Unchecked)
        return item

    def _add_dir(self, parent, dirpath, match):
        dirs, files = FileUtils.list_dir(dirpath)
        for d in dirs:
            item = QTreeWidgetItem([d.name])
            item.setIcon(0, self._dir_icon)
            item.setData(0, PATH_ROLE, None)
            item.setFlags(item.flags() | Qt.ItemIsUserCheckable | Qt.ItemIsAutoTristate)
            item.setCheckState(0, Qt.Unchecked)
            parent.addChild(item)
            self._add_dir(item, d.path, match)
            # Empty folder / no file matches the filter: hide it
            if item.childCount() == 0:
                parent.removeChild(item)
        for f in files:
            if match(f.name):
                parent.addChild(self._file_item(os.path.normpath(f.path), f.name))

    # Drag and drop
    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event):
        paths = [u.toLocalFile() for u in event.mimeData().urls() if u.isLocalFile()]
        dirs = [p for p in paths if os.path.isdir(p)]
        files = [p for p in paths if os.path.isfile(p)]
        if len(dirs) == 1 and not files:
            self.set_folder(dirs[0])
        elif files:
            self.add_files(files)
        event.acceptProposedAction()

    # Selection
    def file_items(self):
        items = []
        it = QTreeWidgetItemIterator(self.tree)
        while it.value():
            if it.value().data(0, PATH_ROLE):
                items.append(it.value())
            it += 1
        return items

    def selected_paths(self):
        return [k[len(LOOSE_PREFIX):] if k.startswith(LOOSE_PREFIX) else k for k in self.selected_order]

    def selected_entries(self, loose_dir):
        # [(path, name_in_package)] in tick order. Files in the folder keep their relative path;
        # loose files go into the folder 'loose_dir'.
        loose_names = dict(zip(self.loose, unique_names(self.loose)))
        out = []
        for k in self.selected_order:
            if k.startswith(LOOSE_PREFIX):
                p = k[len(LOOSE_PREFIX):]
                out.append((p, loose_dir + "/" + loose_names[p]))
            else:
                p = k
                out.append((p, os.path.relpath(p, self.folder).replace("\\", "/")))
        return out

    def archive_name(self, path, loose_dir):
        # Name in the package for one file: inside the open folder -> relative path (keeps subfolders);
        # loose file -> loose_dir/name; anything else -> just the file name.
        path = os.path.normpath(os.path.abspath(path))
        if self.folder:
            root = os.path.normpath(os.path.abspath(self.folder))
            try:
                rel = os.path.relpath(path, root)
            # Different drive (Windows)
            except ValueError:
                rel = ""
            if rel and not rel.startswith(".."):
                return rel.replace("\\", "/")
        if path in self.loose:
            return loose_dir + "/" + dict(zip(self.loose, unique_names(self.loose)))[path]
        return os.path.basename(path)

    def _on_item_changed(self, item, column=0):
        # Ticking a folder makes Qt tick each child file in tree order; each one arrives here
        key = item.data(0, KEY_ROLE)
        if not key:
            return
        if item.checkState(0) == Qt.Checked and key not in self.selected_order:
            self.selected_order.append(key)
        elif item.checkState(0) != Qt.Checked and key in self.selected_order:
            self.selected_order.remove(key)
        if not self._refresh_pending:
            self._refresh_pending = True
            QTimer.singleShot(0, self._refresh_labels)

    def _on_current_changed(self, current, previous):
        path = current.data(0, PATH_ROLE) if current is not None else None
        if path:
            self.fileActivated.emit(path)

    def _refresh_labels(self):
        self._refresh_pending = False
        order = {p: i + 1 for i, p in enumerate(self.selected_order)}
        self.tree.blockSignals(True)
        for item in self.file_items():
            key = item.data(0, KEY_ROLE)
            label = item.data(0, LABEL_ROLE)
            item.setText(0, "[%d]  %s" % (order[key], label) if key in order else label)
        self.tree.blockSignals(False)
        self._update_count()
        self.selectionChanged.emit()

    def _update_count(self):
        n = len(self.selected_order)
        self.count_label.setText(self.tr("n_selected", n=n) if n else self.tr("none_selected"))

    def clear_selection(self):
        self.tree.blockSignals(True)
        root = self.tree.invisibleRootItem()
        for i in range(root.childCount()):
            root.child(i).setCheckState(0, Qt.Unchecked)
        for item in self.file_items():
            item.setCheckState(0, Qt.Unchecked)
        self.tree.blockSignals(False)
        self.selected_order = []
        self._refresh_labels()

    def set_busy(self, busy):
        for w in (self.open_button, self.name_filter, self.tree, self.clear_button, self.clear_all_button):
            w.setEnabled(not busy)
        self.setAcceptDrops(not busy)
