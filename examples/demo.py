import win7qt  # Must be first so DPI env vars are set before PySide6 loads

from pathlib import Path
from PySide6.QtCore import QDate, QTimer, Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QComboBox,
    QDateEdit,
    QFormLayout,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLCDNumber,
    QLabel,
    QLineEdit,
    QListWidget,
    QMenu,
    QProgressBar,
    QPushButton,
    QRadioButton,
    QScrollArea,
    QSlider,
    QSpinBox,
    QSplitter,
    QTabWidget,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)


class Win7Showcase(win7qt.Win7Window):
    def __init__(self):
        super().__init__(
            title="win7qt Showcase - Build 7601 (This Copy of Windows Is Totally Genuine)",
            brand="WEI: 5.9",
            size=(630, 480),
            scrollable=True,
        )

        self._shot_index = 1
        self._progress_val = 68
        self._timer = QTimer(self)
        self._timer.setInterval(75)
        self._timer.timeout.connect(self._tick_progress)

        self.add_menu(
            "File",
            [
                ("Save Screenshot (Snipping Tool)", self._save_screenshot),
                None,
                ("Exit (Never Upgrade to Win 10)", self.close),
            ],
        )
        self.add_menu(
            "View",
            [
                ("1. Controls", lambda: self.tabs.setCurrentIndex(0)),
                ("2. Inputs", lambda: self.tabs.setCurrentIndex(1)),
                ("3. Explorer", lambda: self.tabs.setCurrentIndex(2)),
                ("4. Progress", lambda: self.tabs.setCurrentIndex(3)),
                ("5. Frames", lambda: self.tabs.setCurrentIndex(4)),
                ("6. Dialogs", lambda: self.tabs.setCurrentIndex(5)),
            ],
        )
        self.add_menu("Help", [("About win7qt...", self._show_about)])

        root = QVBoxLayout(self.body)
        root.setContentsMargins(6, 6, 6, 6)

        self.tabs = QTabWidget()
        self.tabs.setMinimumHeight(490)
        self.tabs.addTab(self._build_controls_tab(), "Controls")
        self.tabs.addTab(self._build_inputs_tab(), "Inputs")
        self.tabs.addTab(self._build_explorer_tab(), "Explorer")
        self.tabs.addTab(self._build_progress_tab(), "Progress")
        self.tabs.addTab(self._build_frames_tab(), "Frames")
        self.tabs.addTab(self._build_dialogs_tab(), "Dialogs")
        self.tabs.currentChanged.connect(self._on_tab_changed)
        root.addWidget(self.tabs)

        self._on_tab_changed(0)

    # ------------------------------------------------------------------
    # Tab 1: Buttons, Tooltips, Radios & Checkboxes
    # ------------------------------------------------------------------
    def _build_controls_tab(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setSpacing(10)

        btn_box = QGroupBox("Buttons (Hover for Aero Sky-Blue Glow && Tooltips)")
        btn_row = QHBoxLayout(btn_box)

        b_default = QPushButton("Rate My PC")
        b_default.setDefault(True)
        b_default.setToolTip("Spoiler: Everything is 7.9 except your 5400 RPM HDD (5.9).")
        b_default.clicked.connect(lambda: self.set_status("Windows Experience Index: 5.9 (HDD ruined it again)."))

        b_toggle = QPushButton("Frutiger Aero")
        b_toggle.setCheckable(True)
        b_toggle.setChecked(True)
        b_toggle.setToolTip("Injects 200% more glossy bubbles, dolphins, and glass fish.")
        b_toggle.toggled.connect(lambda v: self.set_status(f"Frutiger Aero: {'MAXIMUM GLOSS' if v else 'Sad Flat Mode'}"))

        b_menu = QPushButton("Troubleshoot")
        popup = QMenu(b_menu)
        for item in (
            "Diagnose Wi-Fi (Could Not Identify Problem)",
            "Check Online for Solution (Never Works)",
            "Plug In 2GB USB for ReadyBoost",
            "Blame Windows Vista",
        ):
            popup.addAction(item, lambda name=item: self.set_status(f"Result: {name}"))
        b_menu.setMenu(popup)

        b_disabled = QPushButton("Upgrade to Win 10")
        b_disabled.setEnabled(False)

        for b in (b_default, b_toggle, b_menu, b_disabled):
            btn_row.addWidget(b)
        btn_row.addStretch(1)
        lay.addWidget(btn_box)

        mid = QHBoxLayout()

        radio_box = QGroupBox("Laptop Power Plan")
        radio_lay = QVBoxLayout(radio_box)
        for idx, label in enumerate((
            "Power Saver (Dim Screen to 2%)",
            "Balanced (Still Dies in 45 Min)",
            "High Performance (Jet Engine Fan)",
        )):
            rb = QRadioButton(label)
            if idx == 1:
                rb.setChecked(True)
            rb.toggled.connect(lambda checked, text=label: checked and self.set_status(f"Power Plan: {text}"))
            radio_lay.addWidget(rb)
        rb_off = QRadioButton("Play Crysis on Intel HD Graphics")
        rb_off.setEnabled(False)
        radio_lay.addWidget(rb_off)
        mid.addWidget(radio_box)

        chk_box = QGroupBox("Desktop Essentials")
        chk_lay = QVBoxLayout(chk_box)

        c1 = QCheckBox("Spam Win+Tab Flip 3D to impress friends")
        c1.setChecked(True)
        c1.toggled.connect(lambda v: self.set_status(f"Flip 3D flex: {'Active' if v else 'Disabled'}"))

        c2 = QCheckBox("Keep giant CPU Meter && Clock gadgets")
        c2.setChecked(True)

        c3 = QCheckBox("Activate Windows later (Maybe)")
        c3.setTristate(True)
        c3.setCheckState(Qt.CheckState.PartiallyChecked)

        c4 = QCheckBox("Stop GWX.exe from nagging (Locked)")
        c4.setEnabled(False)

        for c in (c1, c2, c3, c4):
            chk_lay.addWidget(c)
        mid.addWidget(chk_box)

        lay.addLayout(mid)
        lay.addStretch(1)
        return page

    # ------------------------------------------------------------------
    # Tab 2: Inputs, Dropdown (Wheel-Locked), Date, SpinBox & List
    # ------------------------------------------------------------------
    def _build_inputs_tab(self) -> QWidget:
        page = QWidget()
        lay = QHBoxLayout(page)
        lay.setSpacing(10)

        left_box = QGroupBox("HomeGroup && Rig Info")
        form = QFormLayout(left_box)
        form.setSpacing(8)

        name_edit = QLineEdit("USER-PC (Core 2 Duo)")
        name_edit.textChanged.connect(lambda t: self.set_status(f"PC Name: {t}"))
        form.addRow("Computer:", name_edit)

        pwd_edit = QLineEdit("009soundsystem")
        pwd_edit.setEchoMode(QLineEdit.EchoMode.Password)
        form.addRow("HomeGroup Key:", pwd_edit)

        ro_edit = QLineEdit("C:\\Users\\Public\\Music\\Sample Music")
        ro_edit.setReadOnly(True)
        form.addRow("Sacred Folder:", ro_edit)

        workgroup = QComboBox()
        workgroup.addItems([
            "Unregistered HyperCam 2",
            "Bandicam (www.BANDICAM.com)",
            "FRAPS (24 FPS Yellow Counter)",
            "Windows Live Movie Maker",
        ])
        workgroup.currentTextChanged.connect(lambda t: self.set_status(f"Recorder: {t}"))
        form.addRow("Recorder:", workgroup)

        date_edit = QDateEdit(QDate(2009, 10, 22))
        date_edit.setDisplayFormat("yyyy-MM-dd")
        form.addRow("Peak Humanity:", date_edit)

        spin = QSpinBox()
        spin.setRange(0, 100)
        spin.setValue(75)
        spin.setSuffix(" %")

        slider = QSlider(Qt.Orientation.Horizontal)
        slider.setRange(0, 100)
        slider.setValue(75)
        slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        slider.setTickInterval(20)

        slider.valueChanged.connect(spin.setValue)
        spin.valueChanged.connect(slider.setValue)
        slider.valueChanged.connect(lambda v: self.set_status(f"009 Sound System Volume: {v}%"))

        form.addRow("Volume:", spin)
        form.addRow("Dreamscape:", slider)
        lay.addWidget(left_box, 3)

        right_box = QGroupBox("2010 Desktop Icons")
        right_lay = QVBoxLayout(right_box)
        lst = QListWidget()
        lst.addItems([
            "Kalimba.mp3 (Blue Music Note)",
            "Wildlife.wmv (Glossy Film Reel)",
            "Purble Place (Pink Frosted Cake)",
            "IE 8 (Blue 'e' + Gold Ring)",
            "WinRAR (3 Stacked Books)",
            "VLC (Orange Traffic Cone)",
            "uTorrent (Green 'µ' Badge)",
            "Minecraft (Pixel Grass Block)",
            "Skype (Blue Cloud 'S')",
            "CCleaner (Red 'C' + Broom)",
            "Notepad (Blue Spiral Pad)",
            "MS Paint (Palette + Brush)",
        ])
        lst.setCurrentRow(0)
        lst.currentTextChanged.connect(lambda t: self.set_status(f"Selected: {t}"))
        right_lay.addWidget(lst)
        lay.addWidget(right_box, 3)

        return page

    # ------------------------------------------------------------------
    # Tab 3: Explorer View (QSplitter + QTreeWidget + Sortable Table)
    # ------------------------------------------------------------------
    def _build_explorer_tab(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setSpacing(6)

        splitter = QSplitter(Qt.Orientation.Horizontal)

        tree = QTreeWidget()
        tree.setHeaderLabel("Libraries")
        root_c = QTreeWidgetItem(tree, ["Local Disk (C:)"])
        libs = QTreeWidgetItem(root_c, ["Libraries"])
        QTreeWidgetItem(libs, ["Documents (New Folder (7))"])
        QTreeWidgetItem(libs, ["Music (Kalimba Only)"])
        QTreeWidgetItem(libs, ["Pictures (Tulips && Koala)"])
        games = QTreeWidgetItem(root_c, ["Games"])
        QTreeWidgetItem(games, ["Purble Place"])
        QTreeWidgetItem(games, ["Chess Titans"])
        QTreeWidgetItem(games, ["NFS Most Wanted"])
        tree.expandAll()
        tree.setCurrentItem(libs)
        tree.currentItemChanged.connect(
            lambda cur, _: cur and self.set_status(f"Opened: {cur.text(0)}")
        )

        table = QTableWidget(7, 4)
        table.setHorizontalHeaderLabels(["Process", "Role", "RAM", "Status"])
        table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.setAlternatingRowColors(True)
        table.verticalHeader().setVisible(False)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        rows = [
            ("svchost.exe", "Mystery Hog", "3.4 GB", "Untouchable"),
            ("dwm.exe", "Aero Glass", "64 MB", "Glossy"),
            ("purbleplace.exe", "Cake Sim", "12 MB", "Baking"),
            ("iexplore.exe", "Chrome Installer", "180 MB", "Not Responding"),
            ("gwx.exe", "Win 10 Spy", "42 MB", "Nagging"),
            ("winrar.exe", "40-Day Trial", "8 MB", "Year 16"),
            ("win7qt.py", "UI Shell", "18 KB", "Authentic"),
        ]
        for r, row_data in enumerate(rows):
            for c, val in enumerate(row_data):
                table.setItem(r, c, QTableWidgetItem(val))

        table.setSortingEnabled(True)
        table.selectRow(0)
        table.itemSelectionChanged.connect(
            lambda: self.set_status(f"Process: {table.item(table.currentRow(), 0).text()}")
            if table.currentRow() >= 0
            else None
        )

        splitter.addWidget(tree)
        splitter.addWidget(table)
        splitter.setSizes([190, 400])
        lay.addWidget(splitter)
        return page

    # ------------------------------------------------------------------
    # Tab 4: Animated Emerald Progress Bar + White Sheen + Live Log
    # ------------------------------------------------------------------
    def _build_progress_tab(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setSpacing(8)

        box = QGroupBox("Installing Update 1 of 217 (Do Not Turn Off Your Computer)...")
        box_lay = QVBoxLayout(box)

        top_row = QHBoxLayout()
        self.progress_lbl = QLabel("Applying: KB976932_SP1_FOREVER.MSU  (68%)")
        top_row.addWidget(self.progress_lbl, 1)

        self.lcd = QLCDNumber(3)
        self.lcd.setSegmentStyle(QLCDNumber.SegmentStyle.Flat)
        self.lcd.setFrameStyle(QFrame.Shape.Panel | QFrame.Shadow.Sunken)
        self.lcd.display(self._progress_val)
        top_row.addWidget(self.lcd)
        box_lay.addLayout(top_row)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(self._progress_val)
        box_lay.addWidget(self.progress_bar)

        self.busy_bar = QProgressBar()
        self.busy_bar.setRange(0, 0)
        self.busy_bar.setTextVisible(False)
        box_lay.addWidget(self.busy_bar)

        ctrl_row = QHBoxLayout()
        self.start_btn = QPushButton("Start")
        self.start_btn.setMinimumWidth(76)
        self.start_btn.clicked.connect(self._toggle_progress)

        reset_btn = QPushButton("Reset")
        reset_btn.setMinimumWidth(76)
        reset_btn.clicked.connect(self._reset_progress)

        self.loop_chk = QCheckBox("Loop like Windows Update")
        self.loop_chk.setChecked(True)

        ctrl_row.addWidget(self.start_btn)
        ctrl_row.addWidget(reset_btn)
        ctrl_row.addWidget(self.loop_chk)
        ctrl_row.addStretch(1)
        box_lay.addLayout(ctrl_row)
        lay.addWidget(box)

        log_box = QGroupBox("Windows Update Log")
        log_lay = QVBoxLayout(log_box)
        self.log_view = QTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setPlainText(
            "[00:01] Estimated time remaining: 5 seconds...\n"
            "[00:05] Estimated time remaining: 4 hours 19 minutes...\n"
            "[00:09] Estimated time remaining: 12 seconds (stuck at 99% soon)..."
        )
        log_lay.addWidget(self.log_view)
        lay.addWidget(log_box, 1)

        return page

    def _toggle_progress(self):
        if self._timer.isActive():
            self._timer.stop()
            self.start_btn.setText("Start")
            self.set_status("Update paused.")
        else:
            if self._progress_val >= 100:
                self._progress_val = 0
            self._timer.start()
            self.start_btn.setText("Pause")
            self.set_status("Installing updates... please don't unplug laptop.")

    def _reset_progress(self):
        self._timer.stop()
        self._progress_val = 0
        self.progress_bar.setValue(0)
        self.lcd.display(0)
        self.start_btn.setText("Start")
        self.progress_lbl.setText("Applying: KB976932_SP1_FOREVER.MSU  (0%)")
        self.set_status("Progress reset.")

    def _tick_progress(self):
        self._progress_val += 2
        if self._progress_val > 100:
            if self.loop_chk.isChecked():
                self._progress_val = 0
            else:
                self._progress_val = 100
                self._timer.stop()
                self.start_btn.setText("Start")
                self.log_view.append("[Done] Configuring failed. Reverting changes... (3 hours left)")
                self.set_status("Reverting Windows updates...")
                return

        self.progress_bar.setValue(self._progress_val)
        self.lcd.display(self._progress_val)
        part = 1 + (self._progress_val // 20)
        self.progress_lbl.setText(f"Configuring update {part * 43} of 217  ({self._progress_val}%)")
        if self._progress_val % 20 == 0 and self._progress_val > 0:
            self.log_view.append(f"[{self._progress_val:3d}%] Downloading 14 more security patches for IE 8...")

    # ------------------------------------------------------------------
    # Tab 5: Frame Bevels & ScrollArea with Authentic Win7 Scrollbars
    # ------------------------------------------------------------------
    def _build_frames_tab(self) -> QWidget:
        page = QWidget()
        lay = QHBoxLayout(page)
        lay.setSpacing(10)

        bevel_box = QGroupBox("Frame Styles")
        bevel_lay = QVBoxLayout(bevel_box)
        bevel_lay.setSpacing(8)

        for label, style in (
            ("Panel | Raised", QFrame.Shape.Panel | QFrame.Shadow.Raised),
            ("Panel | Sunken", QFrame.Shape.Panel | QFrame.Shadow.Sunken),
            ("StyledPanel | Sunken", QFrame.Shape.StyledPanel | QFrame.Shadow.Sunken),
            ("Box | Plain", QFrame.Shape.Box | QFrame.Shadow.Plain),
        ):
            lbl = QLabel(label)
            lbl.setFrameStyle(style)
            lbl.setMargin(6)
            bevel_lay.addWidget(lbl)

        sep = QFrame()
        sep.setFrameStyle(QFrame.Shape.HLine | QFrame.Shadow.Sunken)
        bevel_lay.addWidget(sep)
        bevel_lay.addWidget(QLabel("Horizontal divider above"))
        bevel_lay.addStretch(1)
        lay.addWidget(bevel_box, 1)

        scroll_box = QGroupBox("Startup Bloatware (msconfig)")
        scroll_lay = QVBoxLayout(scroll_box)
        area = QScrollArea()
        area.setWidgetResizable(True)

        inner = QWidget()
        inner_lay = QVBoxLayout(inner)
        services = [
            "Desktop Window Manager (Keep!)",
            "Java Auto-Updater (Daily Reminder)",
            "Adobe Flash Player Update Service",
            "Ask Toolbar for Internet Explorer",
            "McAfee Security Scan Plus (Preinstalled)",
            "QuickTime Task (qtask.exe)",
            "iTunes Helper Daemon",
            "Skype Click to Call",
            "Nero BackItUp Scheduler",
            "HP Printer Solution Center (900 MB)",
            "ReadyBoost 2GB Pendrive Turbo",
            "Windows Gadgets Sidebar",
            "Get Windows 10 Nag Daemon (GWX)",
            "WinRAR Trial Expiration Checker",
            "Realtek HD Audio Manager",
            "NVIDIA Control Panel (2011)",
            "Daemon Tools Lite Mount Service",
            "Hamachi LAN Minecraft Tunnel",
        ]
        for i, svc in enumerate(services, start=1):
            cb = QCheckBox(svc)
            cb.setChecked(i % 3 != 0)
            inner_lay.addWidget(cb)
        area.setWidget(inner)
        scroll_lay.addWidget(area)
        lay.addWidget(scroll_box, 1)

        return page

    # ------------------------------------------------------------------
    # Tab 6: Built-in Icons & Two-Tone Aero Dialogs + System Sounds
    # ------------------------------------------------------------------
    def _build_dialogs_tab(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setSpacing(10)

        icon_box = QGroupBox("Built-in Icons (make_win7_icon)")
        icon_row = QHBoxLayout(icon_box)
        for kind in ("app", "info", "warning", "error", "question"):
            cell = QVBoxLayout()
            pic = QLabel()
            pic.setPixmap(win7qt.make_win7_icon(kind))
            pic.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl = QLabel(kind)
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            cell.addWidget(pic)
            cell.addWidget(lbl)
            icon_row.addLayout(cell)
        lay.addWidget(icon_box)

        dlg_box = QGroupBox("Aero Modal Dialogs (With Native Windows Sounds)")
        grid = QGridLayout(dlg_box)
        grid.setSpacing(8)

        for i, (label, handler) in enumerate((
            ("Info Dialog", self._dlg_info),
            ("Warning (UAC)", self._dlg_warning),
            ("Error (Crash)", self._dlg_error),
            ("Confirm (Yes/No)", self._dlg_confirm),
            ("Text Input", self._dlg_ask_text),
            ("Custom Win7Dialog", self._dlg_custom),
        )):
            btn = QPushButton(label)
            btn.clicked.connect(handler)
            grid.addWidget(btn, i // 2, i % 2)

        lay.addWidget(dlg_box)
        lay.addStretch(1)
        return page

    def _dlg_info(self):
        win7qt.info(
            self,
            "Windows Network Diagnostics",
            "Troubleshooting couldn't identify the problem.\n\nTry unplugging your router for 10 seconds and praying.",
        )
        self.set_status("Closed: Helpful Troubleshooter")

    def _dlg_warning(self):
        win7qt.warning(
            self,
            "User Account Control",
            "Do you want to allow 'Totally_Legit_Minecraft_Optifine.exe' from an Unknown Publisher to make changes to this computer?",
        )
        self.set_status("Closed: UAC Warning")

    def _dlg_error(self):
        win7qt.error(
            self,
            "explorer.exe has stopped working",
            "Windows is checking for a solution to the problem...\n\n(Spoiler: It never finds one.)",
        )
        self.set_status("Closed: Classic Win7 Crash")

    def _dlg_confirm(self):
        ok = win7qt.confirm(
            self,
            "WinRAR Evaluation",
            "Your 40-day WinRAR trial expired 14 years ago. Would you like to buy a license today?",
        )
        self.set_status(f"WinRAR license: {'Wait, really?!' if ok else 'Clicked Close like everyone else'}")

    def _dlg_ask_text(self):
        name = win7qt.ask_text(
            self,
            "Notepad YouTube Tutorial (2010)",
            "Enter your intro line (with 009 Sound System playing):",
            default="helo guys today i wil show u how 2 get free club penguin coins...",
        )
        self.set_status(f"Tutorial: {name}" if name is not None else "Cancelled.")

    def _dlg_custom(self):
        dlg = win7qt.Win7Dialog(self, title="Get Windows 10 (Definitely Optional)", resizable=True, icon_kind="app")
        lay = QVBoxLayout(dlg.body)
        lay.setContentsMargins(14, 12, 14, 12)
        lay.setSpacing(10)

        panel = QLabel(
            "Your free upgrade to Windows 10 is scheduled in 15 minutes! "
            "(Just kidding — this is a custom resizable Aero Glass Win7Dialog.)"
        )
        panel.setWordWrap(True)
        panel.setFrameStyle(QFrame.Shape.StyledPanel | QFrame.Shadow.Sunken)
        panel.setMargin(8)
        lay.addWidget(panel)

        btn_row = QHBoxLayout()
        btn_row.addStretch(1)
        ok_btn = QPushButton("Remind Me Never")
        ok_btn.setMinimumWidth(110)
        ok_btn.setDefault(True)
        ok_btn.clicked.connect(dlg.accept)
        btn_row.addWidget(ok_btn)
        lay.addLayout(btn_row)

        dlg.resize(390, 185)
        dlg.exec()
        self.set_status("Closed: Dodged Windows 10 upgrade")

    def _show_about(self):
        win7qt.info(
            self,
            "About win7qt",
            "win7qt — Classic Windows 7 Aero UI shell for PySide6. Maximum Frutiger Aero, zero telemetry.",
        )

    def _on_tab_changed(self, index: int):
        names = ["Controls", "Inputs", "Explorer", "Progress", "Frames", "Dialogs"]
        if 0 <= index < len(names):
            self.set_status(f"Tab {index + 1}/{len(names)}: {names[index]}")

    def _save_screenshot(self):
        out_dir = Path("screenshots_win7")
        out_dir.mkdir(exist_ok=True)
        tab_slug = self.tabs.tabText(self.tabs.currentIndex()).lower()
        out_path = out_dir / f"{self._shot_index:02d}_{tab_slug}.png"
        self._shot_index += 1
        self.grab().save(str(out_path))
        self.set_status(f"Saved {out_path}")


if __name__ == "__main__":
    win7qt.run(Win7Showcase)