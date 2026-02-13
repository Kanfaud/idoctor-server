from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel
from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtGui import QColor, QPalette

import matplotlib
matplotlib.use('QtAgg')
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
import numpy as np

import time
from collections import deque

class MplCanvas(FigureCanvasQTAgg):
    def __init__(self, parent=None, width=5, height=4, dpi=100):
        self.fig = Figure(figsize=(width, height), dpi=dpi)
        self.axes = self.fig.add_subplot(111)
        super(MplCanvas, self).__init__(self.fig)

class ErrorRateGraph(MplCanvas):
    def __init__(self, *args, **kwargs):
        super(ErrorRateGraph, self).__init__(*args, **kwargs)
        self.axes.set_title("Error Rate (Live)")
        self.axes.set_xlabel("Time (s)")
        self.axes.set_ylabel("Errors")
        self.fig.patch.set_facecolor('#ecf0f1')
        self.axes.set_facecolor('#ffffff')
        
    def update_graph(self, start_time, error_timestamps):
        if not error_timestamps:
            self.axes.clear()
            self.axes.set_title("No Errors Detected")
            self.draw()
            return

        current_time = time.time()
        duration = current_time - start_time
        
        # Calculate time relative to start (seconds)
        relative_times = [t - start_time for t in error_timestamps]
        
        # Determine bins (e.g., 5-second intervals) based on duration
        # At least 1 bin, max 20 bins to keep it readable, or fixed width bins?
        # Let's try flexible bins based on duration
        num_bins = max(5, int(duration / 10))
        
        self.axes.clear()
        self.axes.hist(relative_times, bins=num_bins, range=(0, max(duration, 1)), color='#e74c3c', alpha=0.7, rwidth=0.85)
        self.axes.set_title(f"Error Frequency (Last {int(duration)}s)")
        self.axes.set_xlabel("Seconds from Start")
        self.axes.set_ylabel("Count")
        self.axes.grid(True, linestyle='--', alpha=0.5)
        self.draw()

class ComponentPieChart(MplCanvas):
    def __init__(self, *args, **kwargs):
        super(ComponentPieChart, self).__init__(*args, **kwargs)
        self.axes.set_title("Component Failures")
        self.fig.patch.set_facecolor('#ecf0f1')

    def update_chart(self, component_counts):
        self.axes.clear()
        
        if not component_counts:
            self.axes.text(0.5, 0.5, "No Issues Detected", ha='center', va='center')
            self.draw()
            return
            
        labels = list(component_counts.keys())
        sizes = list(component_counts.values())
        
        # Distinct colors
        colors = ['#ff9ff3', '#feca57', '#ff6b6b', '#48dbfb', '#1dd1a1', '#54a0ff']
        
        self.axes.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90, colors=colors[:len(labels)])
        self.axes.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle.
        self.draw()

class StatsPanel(QWidget):
    def __init__(self, stats_engine):
        super().__init__()
        self.stats = stats_engine
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        
        # Title
        title = QLabel("📊 Live Statistics")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 14pt; font-weight: bold; padding: 10px; background: #34495e; color: white;")
        self.layout.addWidget(title)
        
        # Graphs
        self.error_graph = ErrorRateGraph(width=5, height=3, dpi=90)
        self.layout.addWidget(self.error_graph)
        
        self.comp_chart = ComponentPieChart(width=5, height=3, dpi=90)
        self.layout.addWidget(self.comp_chart)
        
        # Summary Labels
        self.summary_layout = QHBoxLayout()
        self.lbl_errors = QLabel("Errors: 0")
        self.lbl_errors.setStyleSheet("color: #e74c3c; font-weight: bold; font-size: 12pt;")
        self.lbl_warnings = QLabel("Warnings: 0")
        self.lbl_warnings.setStyleSheet("color: #f39c12; font-weight: bold; font-size: 12pt;")
        
        self.summary_layout.addWidget(self.lbl_errors)
        self.summary_layout.addWidget(self.lbl_warnings)
        self.layout.addLayout(self.summary_layout)
        
        self.layout.addStretch()
        
        # Timer for updates
        self.timer = QTimer()
        self.timer.timeout.connect(self.refresh_stats)
        self.timer.start(2000)  # Update every 2 seconds to reduce load
        
    def refresh_stats(self):
        # Update graphs
        self.error_graph.update_graph(self.stats.start_time, self.stats.error_timestamps)
        self.comp_chart.update_chart(self.stats.component_counts)
        
        # Update labels
        self.lbl_errors.setText(f"Errors: {self.stats.error_count}")
        self.lbl_warnings.setText(f"Warnings: {self.stats.warning_count}")
