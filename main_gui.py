# FIDAT | Programmer: Amirreza Nemati Mansour
from exports import destinations, write_export
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QTabWidget, QPushButton, QLineEdit, QLabel,
    QTableWidget, QTableWidgetItem, QVBoxLayout, QHBoxLayout, QGridLayout,
    QGroupBox, QRadioButton, QFileDialog, QMessageBox, QAbstractItemView,
    QSizePolicy, QAction, QMenuBar, QTextBrowser, QSpacerItem, QApplication
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap, QFont, QIcon
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
import scipy as sp

from scenarios import Calculations
from inputs import load_data
from plotting import Plotting
import os
from PyQt5.QtWidgets import QDialog, QLabel, QVBoxLayout, QHeaderView
from PyQt5.QtCore import Qt, QTimer
import os
import threading
from PyQt5 import QtGui
from PyQt5 import QtWidgets




class SurfaceIrrigationSystemDesign(QMainWindow):
    def __init__(self):
        super().__init__()

        # Set Window Icon
        self.setWindowIcon(QIcon("resources/icons/furrow_icon.ico"))

        self.setWindowTitle('Furrow Irrigation Design and Assessment Tool (FIDAT)')
        self.resize(850, 630)

        font = QFont("Arial", 10)
        self.setFont(font)

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)

        self.tab_widget = QTabWidget()
        self.tab1 = QWidget()
        self.tab5 = QWidget()
        self.tab2 = QWidget()
        self.tab3 = QWidget()
        self.tab4 = QWidget()

        self.tab_widget.addTab(self.tab1, "Data")
        self.tab_widget.addTab(self.tab5, "Parameters Estimation")
        self.tab_widget.addTab(self.tab2, "Existing Conditions")
        self.tab_widget.addTab(self.tab3, "Optimized Conditions")
        self.tab_widget.addTab(self.tab4, "Optimization table")

        self.main_layout = QVBoxLayout(self.central_widget)
        self.main_layout.addWidget(self.tab_widget)
        self.main_layout.setContentsMargins(5, 5, 5, 5)
        self.main_layout.setSpacing(5)

        self.setup_tab1()
        self.setup_tab2()
        self.setup_tab3()
        self.setup_tab4()
        self.setup_tab5()

        self.calculations = Calculations(self)
        self.plotting = Plotting(self)

        self.setup_menu()

        self.about_widget = None
        self.table.itemChanged.connect(self.invalidate_results)
        for k in 'NSQWI':
            getattr(self,'input'+k+'_data').textChanged.connect(self.invalidate_results)
        for button in self.radio_group.findChildren(QRadioButton):
            button.toggled.connect(self.invalidate_results)
        self.min_length.valueChanged.connect(self.invalidate_results)
        self.max_length.valueChanged.connect(self.invalidate_results)
        self.invalidate_results()
        self.statusBar().showMessage('Load a five-column file and enter positive field parameters.')

    def setup_menu(self):
        menu_bar = QMenuBar(self)
        self.setMenuBar(menu_bar)

        # About Action
        about_action = QAction("About", self)
        about_action.triggered.connect(self.show_about_dialog)
        menu_bar.addAction(about_action)

        # Help Action
        help_action = QAction("Help", self)
        help_action.triggered.connect(self.open_help_pdf)
        menu_bar.addAction(help_action)

    def show_about_dialog(self):
        # Show the splash screen
        pixmap__ = QtGui.QPixmap("resources/icons/loading.png")
        splash = QtWidgets.QSplashScreen(pixmap__)
        splash.setWindowIcon(QIcon("resources/icons/furrow_icon.ico"))
        splash.show()
        QtWidgets.QApplication.processEvents()  # Refresh the interface immediately

        if not hasattr(self, "about_widget") or not self.about_widget:
            self.about_widget = QWidget()
            self.about_widget.setWindowTitle("About")
            self.about_widget.resize(586, 570)

            icon = QIcon("resources/icons/furrow_icon.ico")
            self.about_widget.setWindowIcon(icon)

            layout = QVBoxLayout(self.about_widget)
            horizontal_layout = QHBoxLayout()

            left_spacer = QLabel()

            logo = QLabel()
            pixmap = QPixmap("resources/images/furrow_irrigation__.jpg")
            # Set the label size
            logo.setFixedSize(900, 232)  # Width and height in pixels
            # Scale the image to fit the label
            logo.setPixmap(pixmap.scaled(logo.size(), Qt.KeepAspectRatio))
            logo.setScaledContents(True)  # Enable scaled label contents

            right_spacer = QLabel()

            horizontal_layout.addWidget(left_spacer)
            horizontal_layout.addWidget(logo)
            horizontal_layout.addWidget(right_spacer)

            layout.addLayout(horizontal_layout)

            text_browser = QTextBrowser()
            # HTML content
            html_content = """
            <!DOCTYPE html>
            <html>
            <head>
                <style>
                    body {
                        font-family: Arial, sans-serif;
                        background-color: #f5f7fa;
                        text-align: center;
                        margin: 0;
                        padding: 0;
                    }
                    .container {
                        border-radius: 10px;
                        margin: 20px auto;
                        padding: 20px;
                        box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
                        max-width: 600px;
                    }
                    h1 {
                        color: #1a5f7a;
                        font-size: 24px;
                        margin-bottom: 20px;
                    }
                    h2 {
                        color: #2980b9;
                        font-size: 20px;
                        margin-top: 30px;
                    }
                    p {
                        color: #34495e;
                        font-size: 14px;
                        line-height: 1.6;
                    }
                    .soft-text {
                        color: #7f8c8d;
                        font-size: 12px;
                    }
                </style>
            </head>
            <body>
                <div class="container">
                    <h1>Furrow Irrigation Design and Assessment Tool (FIDAT) - Version 1.1.0</h1>
                    <p>This software provides comprehensive analysis of field conditions, calculating irrigation efficiency and assisting in the design of optimized furrow irrigation systems.</p>
                    <h2>Developer</h2>
                    <p>Amirreza Nemati Mansour</p>
                    <p>amirreza.nemati@ut.ac.ir</p>
                    <h2>Supervisor</h2>
                    <p>Majid Raoof</p>
                    <p>majidraoof2000gmail.com</p>
                    <h2>Initiated and Developed at</h2>
                    <p>Mohaghegh Ardabili University</p>
                </div>
            </body>
            </html>
            """
            # Display the HTML in the text browser
            text_browser.setHtml(html_content)
            layout.addWidget(text_browser)

        self.about_widget.show()
        splash.close()
        self.about_widget.raise_()

    def setup_tab1(self):
        self.tab1_layout = QGridLayout()
        self.tab1.setLayout(self.tab1_layout)
        self.tab1_layout.setContentsMargins(10, 10, 10, 10)
        self.tab1_layout.setSpacing(10)

        # Buttons
        self.input_data_button = QPushButton('Input data')
        self.clear_data_button = QPushButton('Clear data')
        self.calc_data_button = QPushButton('Calculate')
        self.calc_data_button.setEnabled(False)

        self.buttons_layout = QVBoxLayout()
        self.buttons_layout.addWidget(self.input_data_button)
        self.buttons_layout.addWidget(self.clear_data_button)
        self.buttons_layout.addWidget(self.calc_data_button)
        self.buttons_layout.addStretch(1)  # Spacer

        # Input fields and labels
        self.label_n = QLabel("Manning's roughness coefficient :")
        self.inputN_data = QLineEdit('0')
        self.label_S = QLabel('Longitudinal slope of the furrow(m/m) :')
        self.inputS_data = QLineEdit('0')
        self.label_Q = QLabel('Furrow inflow rate(m3/min) :')
        self.inputQ_data = QLineEdit('0')
        self.label_W = QLabel('Furrow width(m) :')
        self.inputW_data = QLineEdit('0')
        self.label_I = QLabel('Net irrigation requirement(cm) :')
        self.inputI_data = QLineEdit('0')

        self.inputs_layout = QGridLayout()
        self.inputs_layout.addWidget(self.label_n, 0, 0)
        self.inputs_layout.addWidget(self.inputN_data, 0, 1)
        self.inputs_layout.addWidget(self.label_S, 1, 0)
        self.inputs_layout.addWidget(self.inputS_data, 1, 1)
        self.inputs_layout.addWidget(self.label_W, 0, 2)
        self.inputs_layout.addWidget(self.inputW_data, 0, 3)
        self.inputs_layout.addWidget(self.label_I, 1, 2)
        self.inputs_layout.addWidget(self.inputI_data, 1, 3)
        self.inputs_layout.addWidget(self.label_Q, 2, 0)
        self.inputs_layout.addWidget(self.inputQ_data, 2, 1)
        self.tail_pct = QtWidgets.QDoubleSpinBox()
        self.tail_pct.setRange(1,200)
        self.tail_pct.setValue(100)
        self.tail_pct.setSuffix(' %')
        self.tail_pct.setToolTip('Tail depth as % of requirement: 80 = 20% deficit, 100 = full, 120 = 20% excess. Not a field average.')
        self.tail_label = QLabel('Tail target: full')
        self.inputs_layout.addWidget(self.tail_label,2,2)
        self.inputs_layout.addWidget(self.tail_pct,2,3)
        self.tail_pct.valueChanged.connect(self.target_changed)
        self.min_length = QtWidgets.QSpinBox()
        self.max_length = QtWidgets.QSpinBox()
        for spin, value in [(self.min_length,3),(self.max_length,999)]:
            spin.setRange(3,5000)
            spin.setValue(value)
            spin.setSuffix(' m')
        self.inputs_layout.addWidget(QLabel('Search minimum (1 m step) :'),3,0)
        self.inputs_layout.addWidget(self.min_length,3,1)
        self.inputs_layout.addWidget(QLabel('Search maximum :'),3,2)
        self.inputs_layout.addWidget(self.max_length,3,3)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(['Infiltration duration(min)', 'cumulative infiltration(cm)', 'Furrow length(m)', 'Advance time(min)', 'Recession time(min)'])
        self.table.setEditTriggers(QAbstractItemView.DoubleClicked)
        self.table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.Stretch)


        # Radio buttons
        self.radio_group = QGroupBox('Infiltration Equations')
        self.radio_layout = QHBoxLayout()
        self.radio_kostiakovlewis = QRadioButton('Kostiakov-Lewis')
        self.radio_kostiakov = QRadioButton('Kostiakov')
        self.radio_philip = QRadioButton('Philip')
        self.radio_scs = QRadioButton('SCS')
        self.radio_layout.addWidget(self.radio_kostiakovlewis)
        self.radio_layout.addWidget(self.radio_kostiakov)
        self.radio_layout.addWidget(self.radio_philip)
        self.radio_layout.addWidget(self.radio_scs)
        self.radio_kostiakovlewis.setChecked(True)
        self.radio_group.setLayout(self.radio_layout)

        self.tab1_layout.addLayout(self.buttons_layout, 0, 0, 3, 1)
        self.tab1_layout.addLayout(self.inputs_layout, 0, 1, 1, 4)
        self.tab1_layout.addWidget(self.table, 2, 0, 1, 5)
        self.tab1_layout.addWidget(self.radio_group, 1, 0,1,5)

        # Connect signals
        self.input_data_button.clicked.connect(self.input_data_clicked)
        self.clear_data_button.clicked.connect(self.clear_data_clicked)
        self.calc_data_button.clicked.connect(self.calc_data_clicked)

    def setup_tab2(self):
        self.tab2_layout = QGridLayout()
        self.tab2.setLayout(self.tab2_layout)
        self.tab2_layout.setContentsMargins(10,10,10,10)
        self.tab2_layout.setSpacing(10)

        # Edit Boxes and Labels
        self.editBox_Vn = QLineEdit('0')
        self.editBox_Vn.setReadOnly(True)
        self.editBox_Vdp = QLineEdit('0')
        self.editBox_Vdp.setReadOnly(True)
        self.editBox_Vin = QLineEdit('0')
        self.editBox_Vin.setReadOnly(True)
        self.editBox_Vr = QLineEdit('0')
        self.editBox_Vr.setReadOnly(True)
        self.editBox_Cu = QLineEdit('0')
        self.editBox_Cu.setReadOnly(True)
        self.editBox_Ae = QLineEdit('0')
        self.editBox_Ae.setReadOnly(True)
        self.editBox_Twr = QLineEdit('0')
        self.editBox_Twr.setReadOnly(True)
        self.editBox_Dpr = QLineEdit('0')
        self.editBox_Dpr.setReadOnly(True)
        self.editBox_tco = QLineEdit('0')
        self.editBox_tco.setReadOnly(True)

        self.label_Vn = QLabel('Vn :')
        self.label_Vdp = QLabel('Vdp :')
        self.label_Vin = QLabel('Vin :')
        self.label_Vr = QLabel('Vr :')
        self.label_Cu = QLabel('CU :')
        self.label_Ae = QLabel('AE :')
        self.label_Twr = QLabel('TWR :')
        self.label_Dpr = QLabel('DPR :')
        self.label_tco = QLabel('Tco :')
        self.label_tco.setToolTip('Calculated cutoff for the selected tail target (red line)')

        # Arrange in grid
        self.tab2_layout.addWidget(self.label_Vn, 0, 0)
        self.tab2_layout.addWidget(self.editBox_Vn, 0, 1)
        self.tab2_layout.addWidget(self.label_Cu, 0, 2)
        self.tab2_layout.addWidget(self.editBox_Cu, 0, 3)
        self.tab2_layout.addWidget(self.label_Vdp, 1, 0)
        self.tab2_layout.addWidget(self.editBox_Vdp, 1, 1)
        self.tab2_layout.addWidget(self.label_Ae, 1, 2)
        self.tab2_layout.addWidget(self.editBox_Ae, 1, 3)
        self.tab2_layout.addWidget(self.label_Vin, 2, 0)
        self.tab2_layout.addWidget(self.editBox_Vin, 2, 1)
        self.tab2_layout.addWidget(self.label_Twr, 2, 2)
        self.tab2_layout.addWidget(self.editBox_Twr, 2, 3)
        self.tab2_layout.addWidget(self.label_Vr, 3, 0)
        self.tab2_layout.addWidget(self.editBox_Vr, 3, 1)
        self.tab2_layout.addWidget(self.label_Dpr, 3, 2)
        self.tab2_layout.addWidget(self.editBox_Dpr, 3, 3)
        self.tab2_layout.addWidget(self.label_tco,4,0)
        self.tab2_layout.addWidget(self.editBox_tco,4,1)
        self.editBox_Wse = QLineEdit('0')
        self.editBox_Wse.setReadOnly(True)
        self.editBox_Wse.setToolTip('Water storage efficiency: beneficial storage / full required volume (%)')
        self.tab2_layout.addWidget(QLabel('WSE :'),4,2)
        self.tab2_layout.addWidget(self.editBox_Wse,4,3)

        

        # Plot area
        self.figure_advance = plt.figure(constrained_layout=True)
        self.canvas_advance = FigureCanvas(self.figure_advance)
        self.save_advance_button = QPushButton('Save Advance / Recession')
        self.save_advance_button.clicked.connect(lambda: self.save_figure(self.figure_advance))
        self.figure_tab2 = plt.figure(constrained_layout=True)
        self.canvas_tab2 = FigureCanvas(self.figure_tab2)

        # Save the depth profile
        self.save_fig2_button = QPushButton('Save Depth Profile')
        self.save_fig2_button.clicked.connect(lambda: self.save_figure(self.figure_tab2))

        scroll = QtWidgets.QScrollArea()
        scroll.setWidgetResizable(True)
        panel = QWidget()
        plot_layout = QVBoxLayout(panel)
        plot_layout.setContentsMargins(0, 0, 0, 0)
        self.canvas_advance.setMinimumSize(750, 290)
        self.canvas_advance.setToolTip('The gray line assumes field cutoff at inlet recession.\n'
                                       'The red line is the calculated cutoff used in the depth profile.\n'
                                       'The green arrow shows the required duration after water reaches the tail.')
        self.canvas_tab2.setMinimumSize(650, 225)
        plot_layout.addWidget(self.canvas_advance, 6)
        plot_layout.addWidget(self.canvas_tab2, 5)
        buttons = QHBoxLayout()
        buttons.addStretch()
        buttons.addWidget(self.save_advance_button)
        buttons.addWidget(self.save_fig2_button)
        plot_layout.addLayout(buttons)
        scroll.setWidget(panel)
        self.tab2_layout.addWidget(scroll, 5, 0, 1, 4)
        self.tab2_layout.setRowStretch(5, 1)

    def setup_tab3(self):
        self.tab3_layout = QGridLayout()
        self.tab3.setLayout(self.tab3_layout)
        self.tab3_layout.setContentsMargins(10,10,10,10)
        self.tab3_layout.setSpacing(10)

        # Edit Boxes
        self.editBox_Vn2 = QLineEdit('0')
        self.editBox_Vn2.setReadOnly(True)
        self.editBox_Vdp2 = QLineEdit('0')
        self.editBox_Vdp2.setReadOnly(True)
        self.editBox_Vin2 = QLineEdit('0')
        self.editBox_Vin2.setReadOnly(True)
        self.editBox_Vr2 = QLineEdit('0')
        self.editBox_Vr2.setReadOnly(True)
        self.editBox_Cu2 = QLineEdit('0')
        self.editBox_Cu2.setReadOnly(True)
        self.editBox_Ae2 = QLineEdit('0')
        self.editBox_Ae2.setReadOnly(True)
        self.editBox_Twr2 = QLineEdit('0')
        self.editBox_Twr2.setReadOnly(True)
        self.editBox_Dpr2 = QLineEdit('0')
        self.editBox_Dpr2.setReadOnly(True)
        self.editBox_Tco = QLineEdit('0')
        self.editBox_Tco.setReadOnly(True)

        # Labels
        self.label_Vn2 = QLabel('Vn :')
        self.label_Vdp2 = QLabel('Vdp :')
        self.label_Vin2 = QLabel('Vin :')
        self.label_Vr2 = QLabel('Vr :')
        self.label_Cu2 = QLabel('CU :')
        self.label_Ae2 = QLabel('AE :')
        self.label_Twr2 = QLabel('TWR :')
        self.label_Dpr2 = QLabel('DPR :')
        self.label_Tco = QLabel('Tco:')

        # Arrange in grid
        self.tab3_layout.addWidget(self.label_Vn2, 0, 0)
        self.tab3_layout.addWidget(self.editBox_Vn2, 0, 1)
        self.tab3_layout.addWidget(self.label_Cu2, 0, 2)
        self.tab3_layout.addWidget(self.editBox_Cu2, 0, 3)
        self.tab3_layout.addWidget(self.label_Vdp2, 1, 0)
        self.tab3_layout.addWidget(self.editBox_Vdp2, 1, 1)
        self.tab3_layout.addWidget(self.label_Ae2, 1, 2)
        self.tab3_layout.addWidget(self.editBox_Ae2, 1, 3)
        self.tab3_layout.addWidget(self.label_Vin2, 2, 0)
        self.tab3_layout.addWidget(self.editBox_Vin2, 2, 1)
        self.tab3_layout.addWidget(self.label_Twr2, 2, 2)
        self.tab3_layout.addWidget(self.editBox_Twr2, 2, 3)
        self.tab3_layout.addWidget(self.label_Vr2, 3, 0)
        self.tab3_layout.addWidget(self.editBox_Vr2, 3, 1)
        self.tab3_layout.addWidget(self.label_Dpr2, 3, 2)
        self.tab3_layout.addWidget(self.editBox_Dpr2, 3, 3)
        self.tab3_layout.addWidget(self.label_Tco,4,0)
        self.tab3_layout.addWidget(self.editBox_Tco,4,1)

        # Optimal Furrow Length
        self.length_optim_label = QLabel('')
        self.length_optim_value = QLabel('')
        self.length_optim_unit = QLabel('')
        self.editBox_Wse2 = QLineEdit('0')
        self.editBox_Wse2.setReadOnly(True)
        self.editBox_Wse2.setToolTip(self.editBox_Wse.toolTip())
        self.tab3_layout.addWidget(QLabel('WSE :'),4,2)
        self.tab3_layout.addWidget(self.editBox_Wse2,4,3)
        self.tab3_layout.addWidget(self.length_optim_value,5,0,1,4)

        # Plots
        self.figure_AE_tab3 = plt.figure(constrained_layout=True)
        self.canvas_AE_tab3 = FigureCanvas(self.figure_AE_tab3)
        self.figure_CU_tab3 = plt.figure(constrained_layout=True)
        self.canvas_CU_tab3 = FigureCanvas(self.figure_CU_tab3)
        self.figure_TWR_tab3 = plt.figure(constrained_layout=True)
        self.canvas_TWR_tab3 = FigureCanvas(self.figure_TWR_tab3)
        

        # Save buttons for plots
        self.save_figAE_button = QPushButton("Save AE Figure")
        self.save_figAE_button.clicked.connect(lambda: self.save_figure(self.figure_AE_tab3))

        self.save_figCU_button = QPushButton("Save CU Figure")
        self.save_figCU_button.clicked.connect(lambda: self.save_figure(self.figure_CU_tab3))

        self.save_figTWR_button = QPushButton("Save TWR Figure")
        self.save_figTWR_button.clicked.connect(lambda: self.save_figure(self.figure_TWR_tab3))

        # Layouts for plots
        plots_layout_top = QHBoxLayout()
        layout_ae = QVBoxLayout()
        layout_ae.addWidget(self.canvas_AE_tab3)
        layout_ae.addWidget(self.save_figAE_button, alignment=Qt.AlignRight)

        layout_cu = QVBoxLayout()
        layout_cu.addWidget(self.canvas_CU_tab3)
        layout_cu.addWidget(self.save_figCU_button, alignment=Qt.AlignRight)

        plots_layout_top.addLayout(layout_ae)
        plots_layout_top.addLayout(layout_cu)

        plots_layout_bottom = QVBoxLayout()
        plots_layout_bottom.addWidget(self.canvas_TWR_tab3)
        plots_layout_bottom.addWidget(self.save_figTWR_button, alignment=Qt.AlignRight)

        self.tab3_layout.addLayout(plots_layout_top, 6, 0, 1, 4)
        self.tab3_layout.addLayout(plots_layout_bottom, 7, 0, 1, 4)

    def setup_tab4(self):
        self.tab4_layout = QVBoxLayout()
        self.tab4.setLayout(self.tab4_layout)
        self.tab4_layout.setContentsMargins(10,10,10,10)
        self.tab4_layout.setSpacing(10)

        # Output data button
        self.output_data_button = QPushButton('Output data')
        self.output_data_button.setToolTip('Export results, inputs and field data as an Excel workbook or three CSV files.')
        self.output_data_button.setEnabled(False)
        self.table1 = QTableWidget()
        self.table1.setColumnCount(10)
        self.table1.setHorizontalHeaderLabels(['X (m)', 'Vn (m3)', 'Vdp (m3)', 'Vin (m3)', 'Vr (m3)', 'CU (%)', 'AE (%)', 'TWR (%)', 'DPR (%)', 'WSE (%)'])
        self.table1.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table1.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        header = self.table1.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.Stretch)

        self.tab4_layout.addWidget(self.output_data_button)
        self.tab4_layout.addWidget(self.table1)
        self.output_data_button.clicked.connect(self.output_data_clicked)

    def setup_tab5(self):
        self.tab5_layout = QGridLayout()
        self.tab5.setLayout(self.tab5_layout)
        self.tab5_layout.setContentsMargins(10, 10, 10, 10)
        self.tab5_layout.setSpacing(10)

        # Main parameter P
        self.label_P = QLabel('P :')
        self.inputP_data = QLineEdit('0')
        self.inputP_data.setReadOnly(True)

        self.p_layout = QHBoxLayout()
        self.p_layout.addWidget(self.label_P)
        self.p_layout.addWidget(self.inputP_data)
        self.p_layout.setSpacing(2)

        self.tab5_layout.addLayout(self.p_layout, 0, 0, 1, 2)

        # Kostiakov-Lewis
        self.group_kostiakovlewis = QGroupBox('Kostiakov-Lewis')
        self.group_kostiakovlewis.setWindowIcon(QIcon("resources/icons/furrow_icon.ico"))
        self.koslew_layout = QGridLayout()
        self.koslew_c_label = QLabel('c :')
        self.koslew_c_edit = QLineEdit('0')
        self.koslew_c_edit.setReadOnly(True)
        self.koslew_a_label = QLabel('a :')
        self.koslew_a_edit = QLineEdit('0')
        self.koslew_a_edit.setReadOnly(True)
        self.koslew_f_label = QLabel('f :')
        self.koslew_f_edit = QLineEdit('0')
        self.koslew_f_edit.setReadOnly(True)
        self.koslew_layout.addWidget(self.koslew_c_label, 0, 0)
        self.koslew_layout.addWidget(self.koslew_c_edit, 0, 1)
        self.koslew_layout.addWidget(self.koslew_a_label, 1, 0)
        self.koslew_layout.addWidget(self.koslew_a_edit, 1, 1)
        self.koslew_layout.addWidget(self.koslew_f_label, 2, 0)
        self.koslew_layout.addWidget(self.koslew_f_edit, 2, 1)
        self.group_kostiakovlewis.setLayout(self.koslew_layout)

        # Kostiakov
        self.group_kostiakov = QGroupBox('Kostiakov')
        self.group_kostiakov.setWindowIcon(QIcon("resources/icons/furrow_icon.ico"))
        self.kos_layout = QGridLayout()
        self.kos_c_label = QLabel('c :')
        self.kos_c_edit = QLineEdit('0')
        self.kos_c_edit.setReadOnly(True)
        self.kos_a_label = QLabel('a :')
        self.kos_a_edit = QLineEdit('0')
        self.kos_a_edit.setReadOnly(True)
        self.kos_layout.addWidget(self.kos_c_label, 0, 0)
        self.kos_layout.addWidget(self.kos_c_edit, 0, 1)
        self.kos_layout.addWidget(self.kos_a_label, 1, 0)
        self.kos_layout.addWidget(self.kos_a_edit, 1, 1)
        self.group_kostiakov.setLayout(self.kos_layout)

        # Philip
        self.group_philip = QGroupBox('Philip')
        self.group_philip.setWindowIcon(QIcon("resources/icons/furrow_icon.ico"))
        self.philip_layout = QGridLayout()
        self.philip_s_label = QLabel('S :')
        self.philip_s_edit = QLineEdit('0')
        self.philip_s_edit.setReadOnly(True)
        self.philip_A_label = QLabel('A :')
        self.philip_A_edit = QLineEdit('0')
        self.philip_A_edit.setReadOnly(True)
        self.philip_layout.addWidget(self.philip_s_label, 0, 0)
        self.philip_layout.addWidget(self.philip_s_edit, 0, 1)
        self.philip_layout.addWidget(self.philip_A_label, 1, 0)
        self.philip_layout.addWidget(self.philip_A_edit, 1, 1)
        self.group_philip.setLayout(self.philip_layout)

        # SCS
        self.group_scs = QGroupBox('SCS')
        self.group_scs.setWindowIcon(QIcon("resources/icons/furrow_icon.ico"))
        self.scs_layout = QGridLayout()
        self.scs_a_label = QLabel('a :')
        self.scs_a_edit = QLineEdit('0')
        self.scs_a_edit.setReadOnly(True)
        self.scs_b_label = QLabel('b :')
        self.scs_b_edit = QLineEdit('0')
        self.scs_b_edit.setReadOnly(True)
        self.scs_c_label = QLabel('c :')
        self.scs_c_edit = QLineEdit('0')
        self.scs_c_edit.setReadOnly(True)
        self.scs_layout.addWidget(self.scs_a_label, 0, 0)
        self.scs_layout.addWidget(self.scs_a_edit, 0, 1)
        self.scs_layout.addWidget(self.scs_b_label, 1, 0)
        self.scs_layout.addWidget(self.scs_b_edit, 1, 1)
        self.scs_layout.addWidget(self.scs_c_label, 2, 0)
        self.scs_layout.addWidget(self.scs_c_edit, 2, 1)
        self.group_scs.setLayout(self.scs_layout)

        self.tab5_layout.addWidget(self.group_kostiakovlewis, 1, 0)
        self.tab5_layout.addWidget(self.group_kostiakov, 1, 1)
        self.tab5_layout.addWidget(self.group_philip, 2, 0)
        self.tab5_layout.addWidget(self.group_scs, 2, 1)

        # Error Metrics (Model Error)
        self.group_model_error = QGroupBox('Model Error')
        self.group_model_error.setWindowIcon(QIcon("resources/icons/furrow_icon.ico"))
        self.error_layout = QGridLayout()
        self.label_Re = QLabel('RE :')
        self.editBox_Re = QLineEdit('0')
        self.editBox_Re.setReadOnly(True)
        self.label_Rmse = QLabel('RMSE :')
        self.editBox_Rmse = QLineEdit('0')
        self.editBox_Rmse.setReadOnly(True)
        self.error_layout.addWidget(self.label_Re, 0, 0)
        self.error_layout.addWidget(self.editBox_Re, 0, 1)
        self.error_layout.addWidget(self.label_Rmse, 1, 0)
        self.error_layout.addWidget(self.editBox_Rmse, 1, 1)
        self.group_model_error.setLayout(self.error_layout)


        self.text_Atn = QLabel('')
        self.text_Atn.setAlignment(Qt.AlignCenter)
        self.error_layout.addWidget(self.text_Atn, 2, 1, 1, 1)


        # Walker Method
        self.group_walker_method = QGroupBox('Advance and recession parameters')
        self.group_walker_method.setWindowIcon(QIcon("resources/icons/furrow_icon.ico"))
        self.walker_layout = QGridLayout()
        self.label_P_walker = QLabel('P :')
        self.editBox_P_walker = QLineEdit('0')
        self.editBox_P_walker.setReadOnly(True)
        self.label_R_walker = QLabel('R :')
        self.editBox_R_walker = QLineEdit('0')
        self.editBox_R_walker.setReadOnly(True)
        self.label_p_walker = QLabel("P' :")
        self.editBox_p_walker = QLineEdit('0')
        self.editBox_p_walker.setReadOnly(True)
        self.label_r_walker = QLabel("R' :")
        self.editBox_r_walker = QLineEdit('0')
        self.editBox_r_walker.setReadOnly(True)
        self.walker_layout.addWidget(self.label_P_walker, 0, 0)
        self.walker_layout.addWidget(self.editBox_P_walker, 0, 1)
        self.walker_layout.addWidget(self.label_R_walker, 1, 0)
        self.walker_layout.addWidget(self.editBox_R_walker, 1, 1)
        self.walker_layout.addWidget(self.label_p_walker, 2, 0)
        self.walker_layout.addWidget(self.editBox_p_walker, 2, 1)
        self.walker_layout.addWidget(self.label_r_walker, 3, 0)
        self.walker_layout.addWidget(self.editBox_r_walker, 3, 1)
        self.group_walker_method.setLayout(self.walker_layout)

        # Add to layout
        self.tab5_layout.addWidget(self.group_model_error, 3, 0)
        self.tab5_layout.addWidget(self.group_walker_method, 3, 1)

    def invalidate_results(self, *_):
        self.output_data_button.setEnabled(False)
        self.table1.setRowCount(0)
        self.calculations = Calculations(self)
        for tab in (self.tab2, self.tab3, self.tab5):
            for field in tab.findChildren(QLineEdit):
                field.clear()
        self.text_Atn.clear()
        self.text_Atn.setStyleSheet('')
        self.length_optim_value.clear()
        self.length_optim_value.setStyleSheet('')
        for key in ('advance','tab2','AE_tab3','CU_tab3','TWR_tab3'):
            fig = getattr(self,'figure_'+key)
            if fig.axes:
                fig.clear()
                getattr(self,'canvas_'+key).draw_idle()
        for button in (self.save_advance_button,self.save_fig2_button,self.save_figAE_button,self.save_figCU_button,self.save_figTWR_button):
            button.setEnabled(False)
        self.statusBar().showMessage('Inputs changed. Click Calculate to obtain new results.')

    def input_data_clicked(self):
        options = QFileDialog.Options()
        filename, _ = QFileDialog.getOpenFileName(
            self, "Select file to Read", "", "Text Files (*.txt *.dat *.TXT);;Excel Files (*.xls *.xlsx *.csv)", options=options)
        if filename:
            try:
                data = load_data(filename)
                self.invalidate_results()
                self.table.blockSignals(True)
                try:
                    self.table.setRowCount(len(data))
                    for i,row in enumerate(data):
                        for j,value in enumerate(row):
                            self.table.setItem(i,j,QTableWidgetItem(str(value)))
                finally:
                    self.table.blockSignals(False)
                self.calc_data_button.setEnabled(True)
                self.statusBar().showMessage(f'{os.path.basename(filename)}: {len(data)} rows loaded. Check inputs and calculate.')
            except Exception as e:
                QMessageBox.critical(self, 'Error', f'Failed to load data: {str(e)}')

    def clear_data_clicked(self):
        self.table.setRowCount(0)
        self.min_length.setValue(3)
        self.max_length.setValue(999)
        self.invalidate_results()
        self.inputN_data.setText('0')
        self.inputP_data.setText('0')
        self.inputQ_data.setText('0')
        self.inputW_data.setText('0')
        self.inputI_data.setText('0')
        self.tail_pct.setValue(100)
        self.statusBar().clearMessage()
        self.inputS_data.setText('0')
        # Clear tab2
        self.editBox_Vn.setText('0')
        self.editBox_Vdp.setText('0')
        self.editBox_Vin.setText('0')
        self.editBox_Vr.setText('0')
        self.editBox_Cu.setText('0')
        self.editBox_Ae.setText('0')
        self.editBox_Twr.setText('0')
        self.editBox_Dpr.setText('0')
        self.editBox_Wse.setText('0')
        self.editBox_Wse2.setText('0')
        self.text_Atn.setText('')
        self.figure_advance.clear()
        self.canvas_advance.draw()
        self.figure_tab2.clear()
        self.canvas_tab2.draw()
        # Clear tab3
        self.editBox_Vn2.setText('0')
        self.editBox_Vdp2.setText('0')
        self.editBox_Vin2.setText('0')
        self.editBox_Vr2.setText('0')
        self.editBox_Cu2.setText('0')
        self.editBox_Ae2.setText('0')
        self.editBox_Twr2.setText('0')
        self.editBox_Dpr2.setText('0')
        self.editBox_Tco.setText('0')
        self.editBox_P_walker.setText('0')
        self.editBox_R_walker.setText('0')
        self.editBox_p_walker.setText('0')
        self.editBox_r_walker.setText('0')
        self.length_optim_label.setText('')
        self.length_optim_value.setText('')
        self.length_optim_unit.setText('')
        self.figure_AE_tab3.clear()
        self.canvas_AE_tab3.draw()
        self.figure_CU_tab3.clear()
        self.canvas_CU_tab3.draw()
        self.figure_TWR_tab3.clear()
        self.canvas_TWR_tab3.draw()
        # Clear tab4
        self.calc_data_button.setEnabled(False)
        self.output_data_button.setEnabled(False)
        self.table1.setRowCount(0)
        # Clear tab5
        self.inputP_data.setText('0')
        self.koslew_c_edit.setText('0')
        self.koslew_a_edit.setText('0')
        self.koslew_f_edit.setText('0')
        self.kos_c_edit.setText('0')
        self.kos_a_edit.setText('0')
        self.philip_s_edit.setText('0')
        self.philip_A_edit.setText('0')
        self.scs_a_edit.setText('0')
        self.scs_b_edit.setText('0')
        self.scs_c_edit.setText('0')
        self.editBox_Re.setText('0')
        self.editBox_Rmse.setText('0')
        QMessageBox.information(self, 'Message', 'Data cleared.')

    def target_changed(self, pct):
        label = 'full' if pct==100 else ('deficit' if pct<100 else 'excess')
        self.tail_label.setText('Tail target: '+label)
        self.invalidate_results()

    def calc_data_clicked(self):
        self.invalidate_results()
        self.statusBar().showMessage('Results invalid until calculation succeeds.')
        try:
            self.calculations.search_min = self.min_length.value()
            self.calculations.search_max = self.max_length.value()
            self.calculations.perform_calculations()
        except (ValueError, ArithmeticError, RuntimeError, IndexError, TypeError) as exc:
            self.statusBar().showMessage('No optimized result: '+str(exc))
            QMessageBox.critical(self,'Scenario error',str(exc))
            return
        for button in (self.save_advance_button,self.save_fig2_button,self.save_figAE_button,self.save_figCU_button,self.save_figTWR_button):
            button.setEnabled(True)
        # Let constrained_layout reserve space for x labels on every resize.
        self.canvas_advance.draw()
        self.canvas_tab2.draw()
        self.canvas_AE_tab3.draw()
        self.canvas_CU_tab3.draw()
        self.canvas_TWR_tab3.draw()

    def output_data_clicked(self):
        filename, selected = QFileDialog.getSaveFileName(
            self, 'Export inputs and optimization results', '',
            'Excel Workbook (*.xlsx);;CSV Files (*.csv)')
        if not filename:
            return
        try:
            paths = destinations(filename, selected)
            existing = [str(p) for p in paths if p.exists() and str(p) != filename]
            if existing and QMessageBox.question(
                    self, 'Replace files?', 'Replace these existing files?\n' + '\n'.join(existing),
                    QMessageBox.Yes | QMessageBox.No, QMessageBox.No) != QMessageBox.Yes:
                return
            write_export(self.calculations, paths)
            QMessageBox.information(self, 'Success', 'Saved:\n' + '\n'.join(map(str, paths)))
        except Exception as e:
            QMessageBox.critical(self, 'Error', f'Failed to save data: {e}')

    def save_figure(self, figure):
        options = QFileDialog.Options()
        filename, _ = QFileDialog.getSaveFileName(
            self, "Save Figure", "", "PNG Files (*.png);;JPEG Files (*.jpg *.jpeg);;PDF Files (*.pdf);;All Files (*)", options=options)
        if filename:
            figure.savefig(filename, dpi=400)
            QMessageBox.information(self, 'Success', 'Figure saved successfully.')

    def open_help_pdf(self):
        # Path to the PDF manual
        from PyQt5.QtCore import QUrl
        pdf_path = os.path.abspath(os.path.join('resources','pdf_help','English.pdf'))
        if not os.path.isfile(pdf_path) or not QtGui.QDesktopServices.openUrl(QUrl.fromLocalFile(pdf_path)):
            QMessageBox.critical(self, 'Error', 'Unable to open resources/pdf_help/English.pdf.')


if __name__ == "__main__":
    import sys
    app = QApplication(sys.argv)
    app.setWindowIcon(QIcon("resources/icons/furrow_icon.ico"))
    window = SurfaceIrrigationSystemDesign()
    window.show()
    sys.exit(app.exec_())
