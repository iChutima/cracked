import sys
import os
import re
import random
import hashlib
import json
import subprocess
import time
import base64
import webbrowser
from datetime import datetime
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTextEdit, QFileDialog, QTabWidget, QMessageBox, QLineEdit, QComboBox, QGroupBox, QRadioButton, QButtonGroup, QScrollArea, QCheckBox, QGridLayout, QSpinBox, QDialog, QDialogButtonBox, QSplashScreen, QListWidget, QFontComboBox
from PyQt5.QtGui import QFont, QIcon, QPixmap, QColor, QFontDatabase
from PyQt5.QtCore import Qt, QTimer, QSize
from mutagen import File
class TracklistTab(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()
    def init_ui(self):
        layout = QVBoxLayout()
        self.lbl_header = QLabel('កម្មវិធីបង្កើត Time Stamp (បែប Visualizer)')
        self.lbl_header.setFont(QFont('Arial', 18, QFont.Bold))
        self.lbl_header.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.lbl_header)
        self.btn_select = QPushButton('📂 រើស Folder ចម្រៀង')
        self.btn_select.setFont(QFont('Arial', 12))
        self.btn_select.setMinimumHeight(40)
        self.btn_select.clicked.connect(self.select_folder)
        layout.addWidget(self.btn_select)
        self.textbox = QTextEdit()
        self.textbox.setFont(QFont('Consolas', 12))
        layout.addWidget(self.textbox)
        self.btn_copy = QPushButton('📋 Copy ទាំងអស់')
        self.btn_copy.setFont(QFont('Arial', 12, QFont.Bold))
        self.btn_copy.setMinimumHeight(50)
        self.btn_copy.setStyleSheet('background-color: #4CAF50; color: white; border-radius: 5px;')
        self.btn_copy.clicked.connect(self.copy_to_clipboard)
        layout.addWidget(self.btn_copy)
        self.setLayout(layout)
    def format_timestamp(self, seconds):
        seconds = int(seconds)
        h = seconds // 3600
        m = seconds % 3600 // 60
        s = seconds % 60
        if h > 0:
            return f'{h:02d}:{m:02d}:{s:02d}'
        else:
            return f'{m:02d}:{s:02d}'
    def select_folder(self):
        folder_path = QFileDialog.getExistingDirectory(self, 'Select Folder')
        if not folder_path:
            return None
        else:
            self.textbox.clear()
            try:
                files = [f for f in os.listdir(folder_path) if f.lower().endswith(('.mp3', '.wav'))]
                files.sort()
            except Exception as e:
                QMessageBox.critical(self, 'Error', f'Cannot read folder: {e}')
                return None
            tracklist_text = ''
            current_seconds = 0
            for filename in files:
                filepath = os.path.join(folder_path, filename)
                try:
                    timestamp_str = self.format_timestamp(current_seconds)
                    clean_name = os.path.splitext(filename)[0]
                    line = f'{timestamp_str:<8} 📍 {clean_name} 🎧\n'
                    tracklist_text += line
                    audio = File(filepath)
                    if audio is not None:
                        duration = audio.info.length
                        current_seconds += duration
                except Exception as e:
                    print(f'Error reading {filename}: {e}')
            self.textbox.setPlainText(tracklist_text)
            total_len_str = self.format_timestamp(current_seconds)
            self.lbl_header.setText(f'សរុប {len(files)} បទ (ចប់នៅម៉ោង: {total_len_str})')
    def copy_to_clipboard(self):
        text = self.textbox.toPlainText()
        clipboard = QApplication.clipboard()
        clipboard.setText(text)
        self.btn_copy.setText('Copy រួចរាល់! ✅')
        QTimer.singleShot(2000, lambda: self.btn_copy.setText('📋 Copy ទាំងអស់'))
class SunoRenamerTab(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()
    def init_ui(self):
        layout = QVBoxLayout()
        self.lbl_instruction = QLabel('Paste ចំណងជើងបទទី ១១ ដល់ ២០ នៅទីនេះ\n(មិនបាច់ដាក់លេខក៏បាន កម្មវិធីនឹងដាក់លេខ ១១-២០ ឱ្យអូតូ)')
        self.lbl_instruction.setFont(QFont('Arial', 12))
        self.lbl_instruction.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.lbl_instruction)
        self.txt_titles = QTextEdit()
        self.txt_titles.setFont(QFont('Arial', 11))
        self.txt_titles.setPlaceholderText('Paste titles here...')
        layout.addWidget(self.txt_titles)
        self.btn_action = QPushButton('📂 ជ្រើសរើស Folder Mp3 & ចាប់ផ្តើមប្ដូរ')
        self.btn_action.setFont(QFont('Arial', 12, QFont.Bold))
        self.btn_action.setMinimumHeight(50)
        self.btn_action.setStyleSheet('background-color: #4CAF50; color: white; border-radius: 5px;')
        self.btn_action.clicked.connect(self.rename_files)
        layout.addWidget(self.btn_action)
        self.setLayout(layout)
    def rename_files(self):
        # irreducible cflow, using cdg fallback
        # ***<module>.SunoRenamerTab.rename_files: Failure: Compilation Error
        input_text = self.txt_titles.toPlainText().strip()
        if not input_text:
            QMessageBox.warning(self, 'ភ្លេចដាក់ចំណងជើង', 'សូម Paste ចំណងជើងបទទី ១១-២០ ចូលក្នុងប្រអប់សិន!')
            return None
        else:
            new_titles = []
            lines = input_text.split('\n')
            for line in lines:
                clean_line = line.strip()
                if clean_line:
                    clean_name = re.sub('^\\d+[\\.\\s]*', '', clean_line)
                    new_titles.append(clean_name)
            if len(new_titles) < 10:
                QMessageBox.warning(self, 'មិនគ្រប់ចំនួន', f'បងបានដាក់តែ {len(new_titles)} បទទេ។ សូមដាក់ឱ្យគ្រប់ ១០ បទ (សម្រាប់លេខ ១១ ដល់ ២០)។')
                return None
            else:
                folder_path = QFileDialog.getExistingDirectory(self, 'ជ្រើសរើស Folder ដែលមានបទចម្រៀង Suno')
                if not folder_path:
                    return None
                else:
                    renamed_count = 0
                    try:
                        files = os.listdir(folder_path)
                        for filename in files:
                            if filename.lower().endswith(('.mp3', '.wav')):
                                match = re.match(r'^(\d+)\.', filename)
                                if match:
                                    original_number = int(match.group(1))
                                    list_index = original_number - 1
                                    if 0 <= list_index < len(new_titles):
                                        new_number = original_number + 10
                                        song_name = new_titles[list_index]
                                        ext = os.path.splitext(filename)[1]
                                        new_filename = f'{new_number}. {song_name}{ext}'
                                        old_path = os.path.join(folder_path, filename)
                                        new_path = os.path.join(folder_path, new_filename)
                                        os.rename(old_path, new_path)
                                        renamed_count += 1
                        QMessageBox.information(self, 'ជោគជ័យ', f'បានប្ដូរឈ្មោះបទចម្រៀងចំនួន {renamed_count} បទ រួចរាល់!')
                    except Exception as e:
                        QMessageBox.critical(self, 'មានបញ្ហា', f'មានកំហុស៖ {str(e)}')
class GeneralRenamerTab(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()
    def init_ui(self):
        layout = QVBoxLayout()
        lbl = QLabel('Paste ឈ្មោះបទថ្មីចូលទីនេះ (កម្មវិធីនឹងដាក់លេខ ០១-២០ ឱ្យអូតូ)')
        lbl.setFont(QFont('Arial', 11))
        layout.addWidget(lbl)
        self.txt_titles = QTextEdit()
        self.txt_titles.setFont(QFont('Consolas', 11))
        layout.addWidget(self.txt_titles)
        btn_layout = QHBoxLayout()
        btn_clear = QPushButton('លុបចោល')
        btn_clear.clicked.connect(self.txt_titles.clear)
        btn_clear.setStyleSheet('background-color: #d32f2f; color: white;')
        btn_paste = QPushButton('Paste')
        btn_paste.clicked.connect(self.txt_titles.paste)
        btn_paste.setStyleSheet('background-color: #444; color: white;')
        btn_layout.addWidget(btn_clear)
        btn_layout.addWidget(btn_paste)
        layout.addLayout(btn_layout)
        btn_run = QPushButton('🚀 ជ្រើសរើស Folder & ប្ដូរឈ្មោះភ្លាម')
        btn_run.setFont(QFont('Arial', 12, QFont.Bold))
        btn_run.setStyleSheet('background-color: #007acc; color: white; padding: 10px;')
        btn_run.clicked.connect(self.run_renamer)
        layout.addWidget(btn_run)
        self.setLayout(layout)
    def run_renamer(self):
        input_text = self.txt_titles.toPlainText().strip()
        if not input_text:
            QMessageBox.warning(self, 'Empty', 'សូម Paste ឈ្មោះបទចម្រៀងសិន!')
            return None
        else:
            new_titles = [re.sub('^[#\\d\\.\\-\\s]+', '', line.strip()) for line in input_text.split('\n') if line.strip()]
            folder_path = QFileDialog.getExistingDirectory(self, 'ជ្រើសរើស Folder ចម្រៀង')
            if not folder_path:
                return None
            else:
                try:
                    files = [f for f in os.listdir(folder_path) if f.lower().endswith(('.mp3', '.wav'))]
                    files.sort()
                    renamed_count = 0
                    limit = min(len(files), len(new_titles))
                    for i in range(limit):
                        ext = os.path.splitext(files[i])[1]
                        new_name = f'{i + 1:02d}. {new_titles[i]}{ext}'
                        os.rename(os.path.join(folder_path, files[i]), os.path.join(folder_path, new_name))
                        renamed_count += 1
                    QMessageBox.information(self, 'ជោគជ័យ', f'បានប្ដូរឈ្មោះ {renamed_count} បទ!')
                except Exception as e:
                    QMessageBox.critical(self, 'Error', str(e))
class PromptGeneratorTab(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()
    def init_ui(self):
        layout = QVBoxLayout()
        lbl1 = QLabel('ជំហានទី ១: ចុចប៊ូតុងពណ៌បៃតង ដើម្បីទៅយកឈ្មោះបទចម្រៀងពី Folder')
        lbl1.setFont(QFont('Arial', 11))
        layout.addWidget(lbl1)
        btn_scan = QPushButton('📂 ស្កេន Folder យកឈ្មោះបទ (Scan MP3/WAV)')
        btn_scan.setFont(QFont('Arial', 12, QFont.Bold))
        btn_scan.setStyleSheet('background-color: #2e7d32; color: white; padding: 8px;')
        btn_scan.clicked.connect(self.scan_and_generate)
        layout.addWidget(btn_scan)
        lbl2 = QLabel('ជំហានទី ២: Copy Prompt ខាងក្រោមនេះ យកទៅដាក់ក្នុង AI')
        lbl2.setFont(QFont('Arial', 11))
        layout.addWidget(lbl2)
        self.txt_prompt = QTextEdit()
        self.txt_prompt.setFont(QFont('Consolas', 10))
        self.txt_prompt.setStyleSheet('color: #00ff00; background-color: #2d2d2d;')
        layout.addWidget(self.txt_prompt)
        btn_copy = QPushButton('📋 Copy Prompt ទាំងអស់')
        btn_copy.setFont(QFont('Arial', 11))
        btn_copy.setStyleSheet('background-color: #444; color: white; padding: 8px;')
        btn_copy.clicked.connect(self.copy_prompt)
        layout.addWidget(btn_copy)
        self.setLayout(layout)
    def scan_and_generate(self):
        folder_path = QFileDialog.getExistingDirectory(self, 'ជ្រើសរើស Folder')
        if not folder_path:
            return None
        else:
            try:
                files = [f for f in os.listdir(folder_path) if f.lower().endswith(('.mp3', '.wav'))]
                files.sort()
                if not files:
                    QMessageBox.warning(self, 'ទទេ', 'រកមិនឃើញ MP3/WAV ក្នុង Folder នេះទេ។')
                    return
                else:
                    clean_titles = []
                    for f in files:
                        name = os.path.splitext(f)[0]
                        name = re.sub('\\(\\d+\\)$', '', name).strip()
                        name = re.sub('^[#\\d\\.\\-\\s]+', '', name).strip()
                        clean_titles.append(name)
                    song_list_str = '\n'.join([f'{i + 1}. {title}' for i, title in enumerate(clean_titles)])
                    ai_prompt = f'I have a music album collection with the following raw tracklist:\n\n{song_list_str}\n\n--------------------------------------------------\nPlease act as a professional Creative Director and YouTube SEO Expert. Perform the following tasks for me:\n\nTASK 1: REWRITE TITLES\nRewrite each song title to be more poetic, emotional, and catchy (English Only). Output as a clean numbered list suitable for copy-pasting. Keep the original meaning/vibe but make it sound professional.\n\nTASK 2: CREATE MAIN VIDEO TITLE\nGenerate 3 options for a Viral YouTube Video Title suitable for this full collection.\n\nTASK 3: YOUTUBE DESCRIPTION & TIMESTAMPS\nWrite a full YouTube Description including:\n- An emotional intro text.\n- The full tracklist with timestamps (assume 3 mins per song for now) using the NEW English titles.\n- A call to action (Subscribe).\n\nTASK 4: TAGS & HASHTAGS\nGenerate a list of high-traffic YouTube Tags and Hashtags related to this music style.\n'
                    self.txt_prompt.setPlainText(ai_prompt)
                    QMessageBox.information(self, 'ជោគជ័យ', f'បានបង្កើត Prompt សម្រាប់ {len(files)} បទរួចរាល់!')
            except Exception as e:
                QMessageBox.critical(self, 'Error', str(e))
    def copy_prompt(self):
        clipboard = QApplication.clipboard()
        clipboard.setText(self.txt_prompt.toPlainText())
        QMessageBox.information(self, 'Copied', 'បាន Copy Prompt ទុកក្នុង Clipboard ហើយ!')
MUSIC_ENGINE = {'Khmer Romvong': 'Upbeat traditional Khmer dance, 4/4 rhythm, hand drums (Skor), high-pitched flute (Khloy), festive circle dance vibe', 'Khmer Kantrem': 'Fast tempo, Surin style, syncopated drum beat, fast violin (Tro), energetic folk dance', 'Khmer Saravan': 'Groovy slow dance, traditional Lao-Khmer influence, steady drum kick, melodic vocal flow', 'Lofi Hip Hop': 'Chill beat, low fidelity, vinyl crackle, relaxing guitar, nostalgic atmosphere', 'Sad Piano Ballad': 'Slow emotional piano, melancholic strings, cinematic atmosphere, heartbreak vibe', 'Disco Remix': 'High energy club mix, electronic bass, 80s synth pop influence, dance floor filler', 'EDM Club': 'Heavy drop, synthesizer lead, pounding kick drum, festival energy'}
class SpecialTagsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('Special Tags Configuration')
        layout = QVBoxLayout()
        self.checks = []
        tags = ['[Spoken Word] 🗣️', '[Silence] 🔇', '[Drop] 🔥', '[Hook] 🪝']
        for t in tags:
            chk = QCheckBox(t)
            layout.addWidget(chk)
            self.checks.append(chk)
        layout.addWidget(QLabel('Apply to Songs (e.g. \'1, 3\' or \'All\'):'))
        self.txt_songs = QLineEdit('All')
        layout.addWidget(self.txt_songs)
        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addWidget(btns)
        self.setLayout(layout)
    def get_data(self):
        selected = []
        for chk in self.checks:
            if chk.isChecked():
                selected.append(chk.text().split(']')[0] + ']')
        return (selected, self.txt_songs.text())
class StructureBuilderDialog(QDialog):
    def __init__(self, parent=None, current_structure=None):
        super().__init__(parent)
        self.setWindowTitle('អ្នកបង្កើតប្លង់បទចម្រៀង (Custom Structure Builder)')
        self.resize(800, 600)
        self.setStyleSheet('background-color: #2b2b2b; color: white; font-family: \'Segoe UI\', \'Khmer OS Battambang\';')
        self.structure = list(current_structure) if current_structure else []
        self.initUI()
    def initUI(self):
        layout = QHBoxLayout()
        left_layout = QVBoxLayout()
        lbl_add = QLabel('ចុចដើម្បីបន្ថែមផ្នែក (Add Parts):')
        lbl_add.setFont(QFont('Arial', 14, QFont.Bold))
        lbl_add.setStyleSheet('color: #00E5FF;')
        left_layout.addWidget(lbl_add)
        parts = [('Intro', 'អារម្ភបទ (Intro)'), ('Verse', 'វគ្គច្រៀង (Verse)'), ('Pre-Chorus', 'វគ្គភ្ជាប់ (Pre-Chorus)'), ('Chorus', 'វគ្គបន្ទរ (Chorus)'), ('Bridge', 'វគ្គប្តូរអារម្មណ៍ (Bridge)'), ('Rap', 'វគ្គរ៉េប (Rap)'), ('Instrumental', 'ភ្លេងសុទ្ធ (Solo)'), ('Drop', 'ភ្លេងកន្ត្រាក់ (Drop)'), ('Outro', 'បញ្ចប់បទ (Outro)')]
        for eng, kh in parts:
            btn = QPushButton(kh)
            btn.setMinimumHeight(45)
            btn.setStyleSheet('background-color: #444; color: white; font-size: 14px; border-radius: 5px; text-align: left; padding-left: 15px;')
            btn.clicked.connect(lambda checked, e=eng: self.add_part(e))
            left_layout.addWidget(btn)
        left_layout.addStretch()
        layout.addLayout(left_layout, 1)
        right_layout = QVBoxLayout()
        lbl_list = QLabel('ប្លង់បទរបស់អ្នក (Your Structure):')
        lbl_list.setFont(QFont('Arial', 14, QFont.Bold))
        lbl_list.setStyleSheet('color: #00FF00;')
        right_layout.addWidget(lbl_list)
        self.list_widget = QListWidget()
        self.list_widget.setFont(QFont('Arial', 12))
        self.list_widget.setStyleSheet('background-color: #1e1e1e; border: 1px solid #555;')
        self.refresh_list()
        right_layout.addWidget(self.list_widget)
        ctrl_layout = QHBoxLayout()
        btn_clear = QPushButton('🗑️ លុបទាំងអស់')
        btn_clear.setStyleSheet('background-color: #D32F2F;')
        btn_clear.clicked.connect(self.clear_all)
        btn_del = QPushButton('❌ លុបមួយ')
        btn_del.setStyleSheet('background-color: #FF9800;')
        btn_del.clicked.connect(self.remove_item)
        self.btn_save = QPushButton('✅ យល់ព្រម (Save)')
        self.btn_save.setStyleSheet('background-color: #4CAF50; font-weight: bold;')
        self.btn_save.clicked.connect(self.accept)
        ctrl_layout.addWidget(btn_clear)
        ctrl_layout.addWidget(btn_del)
        ctrl_layout.addWidget(self.btn_save)
        right_layout.addLayout(ctrl_layout)
        layout.addLayout(right_layout, 2)
        self.setLayout(layout)
    def add_part(self, part_name):
        self.structure.append(part_name)
        self.refresh_list()
    def remove_item(self):
        row = self.list_widget.currentRow()
        if row >= 0:
            self.structure.pop(row)
            self.refresh_list()
    def clear_all(self):
        self.structure = []
        self.refresh_list()
    def refresh_list(self):
        self.list_widget.clear()
        v_count = 0
        r_count = 0
        kh_map = {'Intro': 'អារម្ភបទ (Intro)', 'Verse': 'វគ្គច្រៀង (Verse)', 'Pre-Chorus': 'វគ្គភ្ជាប់ (Pre-Chorus)', 'Chorus': 'វគ្គបន្ទរ (Chorus)', 'Bridge': 'វគ្គប្តូរអារម្មណ៍ (Bridge)', 'Rap': 'វគ្គរ៉េប (Rap)', 'Instrumental': 'ភ្លេងសុទ្ធ (Solo)', 'Drop': 'ភ្លេងកន្ត្រាក់ (Drop)', 'Outro': 'បញ្ចប់បទ (Outro)'}
        for part in self.structure:
            display = kh_map.get(part, part)
            if part == 'Verse':
                v_count += 1
                display += f' {v_count}'
            else:
                if part == 'Rap':
                    r_count += 1
                    display += f' {r_count}'
            self.list_widget.addItem(display)
KHMER_RHYME_DATA = '--- ស្រះ ា (Sra A) ---\nស្នេហា, ជីវា, រៀមរ៉ា, ឯកា, ចិន្តា, ខ្លោចផ្សា, គ្រួសារ, យាត្រា, រក្សា, ពិចារណា, ករុណា, មាតា, បិតា, វេទនា, ធរណី, នារី\n\n--- ស្រះ ែ (Sra Ae) ---\nថែ, ក្បែរ, តែ, ខ្មែរ, ហែរ, ស្បែក, ភ្នែក, ចម្លែក, ហែក, ជ្រែក, ទឹកភ្នែក, យំយែក\n\n--- ស្រះ ី (Sra Ey/I) ---\nថ្មី, ស្រី, ប្ដី, ទី, គីរី, វារី, ពិសី, ហឫទ័យ, និស្ស័យ, អាល័យ, ភ័យ, ជ័យ\n\n--- ស្រះ ូ (Sra Ou) ---\nយូរ, គូ, ធូរ, គ្រូ, ស្បូវ, ផ្លូវ, រដូវ, អាស្រូវ, ម៉ោងប្ដូរ\n\n--- ស្រះ ាំ (Sra Am) ---\nចាំ, ឆ្នាំ, ផ្ដាំ, កម្ម, ឈាម, ក្រៀម, ស្ងៀម, ត្រៀម, ភ្លាម\n\n--- ស្រះ ុំ (Sra Om) ---\nជុំ, ឃុំ, មុំ, ក្រមុំ, ភ្នំ, នំ, ធំ, សម, គំនុំ\n\n--- ស្រះ ៀ (Sra Ie) ---\nរៀន, ឈាន, ហ៊ាន, មាន, ស្ពាន, គ្មាន, វិញ្ញាណ, ទៀង, ៀង\n\n--- ស្រះ ង (Sra Ong/Ang) ---\nបង, ឆ្លង, ម្ដង, ផ្សង, គ្រង, ខ្នង, រៀមច្បង, បំណង, ទំនង\n'
class RhymeHelperDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('📖 Rhyme Helper & Dictionary')
        self.resize(600, 500)
        self.setStyleSheet('background-color: #2b2b2b; color: white; font-family: \'Segoe UI\', \'Khmer OS Battambang\';')
        layout = QVBoxLayout()
        tabs = QTabWidget()
        tabs.setStyleSheet('QTabWidget::pane { border: 1px solid #444; } QTabBar::tab { background: #333; color: #aaa; padding: 10px; } QTabBar::tab:selected { background: #555; color: white; }')
        tab_ai = QWidget()
        ai_layout = QVBoxLayout()
        ai_layout.addWidget(QLabel('វាយពាក្យដែលចង់រកជួន (Type a word to find rhymes):'))
        self.txt_word = QLineEdit()
        self.txt_word.setPlaceholderText('ឧទាហរណ៍: ស្នេហា, ទឹកភ្នែក...')
        self.txt_word.setStyleSheet('padding: 10px; font-size: 14px; background: #1e1e1e; border: 1px solid #555; color: #00FF00;')
        ai_layout.addWidget(self.txt_word)
        btn_gen = QPushButton('🤖 បង្កើត Prompt ឱ្យ AI រកពាក្យជួន')
        btn_gen.setMinimumHeight(40)
        btn_gen.setStyleSheet('background-color: #6200EA; color: white; padding: 10px; font-weight: bold;')
        btn_gen.setCursor(Qt.PointingHandCursor)
        btn_gen.clicked.connect(self.generate_prompt)
        ai_layout.addWidget(btn_gen)
        self.txt_result = QTextEdit()
        self.txt_result.setPlaceholderText('Prompt will appear here...')
        self.txt_result.setStyleSheet('background: #1e1e1e; border: 1px solid #555; color: #00E5FF;')
        ai_layout.addWidget(self.txt_result)
        btn_copy = QPushButton('📋 Copy Prompt')
        btn_copy.setMinimumHeight(40)
        btn_copy.setStyleSheet('background-color: #4CAF50; color: white; padding: 10px; font-weight: bold;')
        btn_copy.setCursor(Qt.PointingHandCursor)
        btn_copy.clicked.connect(self.copy_prompt)
        ai_layout.addWidget(btn_copy)
        tab_ai.setLayout(ai_layout)
        tabs.addTab(tab_ai, '🤖 AI Rhyme Finder')
        tab_bank = QWidget()
        bank_layout = QVBoxLayout()
        self.txt_bank = QTextEdit()
        self.txt_bank.setReadOnly(True)
        self.txt_bank.setPlainText(KHMER_RHYME_DATA)
        self.txt_bank.setStyleSheet('background: #1e1e1e; border: 1px solid #555; color: #FFD700; font-size: 14px;')
        bank_layout.addWidget(self.txt_bank)
        tab_bank.setLayout(bank_layout)
        tabs.addTab(tab_bank, '📚 Khmer Rhyme Bank')
        layout.addWidget(tabs)
        self.setLayout(layout)
    def generate_prompt(self):
        word = self.txt_word.text().strip()
        if not word:
            return None
        else:
            prompt = f'Act as a professional Khmer Songwriter. List 30 Khmer words that rhyme with \'{word}\'.\nGroup them by:\n1. Perfect Rhymes (ជួនល្អ)\n2. Near Rhymes (ជួនមិនល្អ)\n3. Emotional/Poetic Words (ពាក្យកាព្យ)\nOutput format: Word - Meaning (in English).'
            self.txt_result.setPlainText(prompt)
    def copy_prompt(self):
        clipboard = QApplication.clipboard()
        clipboard.setText(self.txt_result.toPlainText())
        QMessageBox.information(self, 'Copied', 'Prompt copied! Paste it into ChatGPT/Claude.')
class SunoGeneratorTab(QWidget):
    def __init__(self):
        super().__init__()
        self.special_rules = []
        self.custom_structure = []
        self.hue = 0
        self.initUI()
    def initUI(self):
        main_layout = QVBoxLayout()
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        content_widget = QWidget()
        self.layout = QVBoxLayout(content_widget)
        self.apply_theme(True)
        input_group = QGroupBox('🛠️ 1. MAIN SETUP & MIXER')
        input_layout = QVBoxLayout()
        country_layout = QHBoxLayout()
        country_layout.addWidget(QLabel('Main Language:'))
        self.country_input = QComboBox()
        self.country_input.addItems(['Khmer', 'English', 'Korean', 'Japanese', 'Chinese', 'India'])
        self.country_input.setEditable(True)
        country_layout.addWidget(self.country_input)
        country_layout.addWidget(QLabel('Rhyme:'))
        self.rhyme_input = QComboBox()
        self.rhyme_input.addItems(['Natural (Default)', 'AABB (Couplet)', 'ABAB (Alternate)', 'AAAA (Monorhyme)'])
        self.rhyme_input.setFixedWidth(120)
        country_layout.addWidget(self.rhyme_input)
        country_layout.addWidget(QLabel('Syllables:'))
        self.syllable_input = QSpinBox()
        self.syllable_input.setRange(0, 20)
        self.syllable_input.setValue(0)
        self.syllable_input.setSpecialValueText('Auto')
        self.syllable_input.setFixedWidth(70)
        country_layout.addWidget(self.syllable_input)
        input_layout.addLayout(country_layout)
        topic_layout = QHBoxLayout()
        topic_layout.addWidget(QLabel('Story Topic:'))
        self.topic_input = QLineEdit()
        self.topic_input.setPlaceholderText('Ex: Love, Heartbreak, Life Struggle...')
        self.topic_input.textChanged.connect(self.auto_detect_language)
        topic_layout.addWidget(self.topic_input)
        self.btn_translate = QPushButton('🌐 EN')
        self.btn_translate.setFixedWidth(50)
        self.btn_translate.setToolTip('Translate Khmer to English')
        self.btn_translate.setStyleSheet('background-color: #00897B; color: white; font-weight: bold;')
        self.btn_translate.clicked.connect(self.translate_topic)
        topic_layout.addWidget(self.btn_translate)
        input_layout.addLayout(topic_layout)
        count_layout = QHBoxLayout()
        count_layout.addWidget(QLabel('Number of Songs (1-30):'))
        self.song_count_input = QSpinBox()
        self.song_count_input.setRange(1, 30)
        self.song_count_input.setValue(10)
        self.song_count_input.setFixedWidth(100)
        count_layout.addWidget(self.song_count_input)
        input_layout.addLayout(count_layout)
        vocal_group_box = QGroupBox('Vocals Configuration')
        vocal_layout = QHBoxLayout()
        gender_layout = QHBoxLayout()
        self.vocal_bg = QButtonGroup()
        self.rb_m = QRadioButton('Male Solo')
        self.rb_f = QRadioButton('Female Solo')
        self.rb_mf = QRadioButton('Male + Female')
        self.rb_mm = QRadioButton('Male + Male')
        self.rb_ff = QRadioButton('Female + Female')
        self.rb_m.setChecked(True)
        self.vocal_bg.addButton(self.rb_m)
        self.vocal_bg.addButton(self.rb_f)
        self.vocal_bg.addButton(self.rb_mf)
        self.vocal_bg.addButton(self.rb_mm)
        self.vocal_bg.addButton(self.rb_ff)
        vocal_layout.addWidget(self.rb_m)
        vocal_layout.addWidget(self.rb_f)
        vocal_layout.addWidget(self.rb_mf)
        vocal_layout.addWidget(self.rb_mm)
        vocal_layout.addWidget(self.rb_ff)
        tone_layout = QHBoxLayout()
        tone_layout.addWidget(QLabel('Voice Tone (តូច/ធំ):'))
        self.tone_input = QComboBox()
        self.tone_input.addItems(['Normal (ធម្មតា)', 'Soft / Whisper (សំឡេងតូច/ស្រទន់)', 'Deep / Baritone (សំឡេងធំ/ធ្ងន់)', 'High Pitch / Airy (សំឡេងខ្ពស់/តូចស្រួច)', 'Powerful / Belting (សំឡេងធំ/ស្រែក)'])
        tone_layout.addWidget(self.tone_input)
        vocal_layout.addLayout(tone_layout)
        vocal_group_box.setLayout(vocal_layout)
        input_layout.addWidget(vocal_group_box)
        style_layout = QHBoxLayout()
        style_layout.addWidget(QLabel('Style:'))
        self.style_input = QLineEdit()
        self.style_input.setText('Pop Ballad')
        style_layout.addWidget(self.style_input)
        self.btn_structure = QPushButton('🎛️ បង្កើតប្លង់បទ (Custom Structure)')
        self.btn_structure.setMinimumHeight(45)
        self.btn_structure.clicked.connect(self.open_structure_builder)
        style_layout.addWidget(self.btn_structure)
        self.rgb_timer = QTimer(self)
        self.rgb_timer.timeout.connect(self.update_rgb_button)
        self.rgb_timer.start(100)
        self.btn_rhyme = QPushButton('📖 Rhyme Helper')
        self.btn_rhyme.setMinimumHeight(45)
        self.btn_rhyme.setStyleSheet('background-color: #673AB7; color: white; font-weight: bold;')
        self.btn_rhyme.clicked.connect(self.open_rhyme_helper)
        style_layout.addWidget(self.btn_rhyme)
        self.chk_bass = QCheckBox('Bass Boost (808)')
        style_layout.addWidget(self.chk_bass)
        self.chk_manual_style = QCheckBox('Only Write Myself (Disable Vibe Rotation)')
        self.chk_manual_style.setStyleSheet('color: #ff5555; font-weight: bold;')
        style_layout.addWidget(self.chk_manual_style)
        input_layout.addLayout(style_layout)
        input_group.setLayout(input_layout)
        self.layout.addWidget(input_group)
        guest_group = QGroupBox('🤝 2. GUEST ARTIST MIXER (Multi-Part Select)')
        guest_main_layout = QVBoxLayout()
        self.guests = []
        guest_parts_options = ['Intro', 'Verse 1', 'Verse 2', 'Pre-Chorus', 'Chorus', 'Rap', 'Outro']
        for i in range(1, 4):
            row_top = QHBoxLayout()
            row_top.addWidget(QLabel(f'Guest {i}:'))
            g_name = QComboBox()
            g_name.setEditable(True)
            g_name.addItems(['', 'English', 'Khmer', 'Korean', 'Japanese', 'Chinese', 'Thai', 'Vietnamese', 'India', 'French', 'Spanish', 'Russian'])
            g_name.lineEdit().setPlaceholderText('Select or Type Country')
            g_songs = QLineEdit()
            g_songs.setPlaceholderText('Song No. (e.g. 1, 5)')
            row_top.addWidget(g_name)
            row_top.addWidget(g_songs)
            guest_main_layout.addLayout(row_top)
            parts_layout = QGridLayout()
            g_checkboxes = {}
            col = 0
            row = 0
            for part in guest_parts_options:
                chk = QCheckBox(part)
                parts_layout.addWidget(chk, row, col)
                g_checkboxes[part] = chk
                col += 1
                if col > 6:
                    col = 0
                    row += 1
            guest_main_layout.addLayout(parts_layout)
            line = QLabel('--------------------------------------------------')
            line.setAlignment(Qt.AlignCenter)
            guest_main_layout.addWidget(line)
            self.guests.append({'name': g_name, 'songs': g_songs, 'checks': g_checkboxes})
        guest_group.setLayout(guest_main_layout)
        self.layout.addWidget(guest_group)
        self.output_text = QTextEdit()
        self.output_text.setPlaceholderText('Result will appear here...')
        self.layout.addWidget(self.output_text)
        btn_layout = QHBoxLayout()
        self.btn_clear = QPushButton('🗑️ CLEAR ALL')
        self.btn_clear.setMinimumHeight(50)
        self.btn_clear.setStyleSheet('background-color: #546E7A; color: white; font-weight: bold;')
        self.btn_clear.clicked.connect(self.clear_all_inputs)
        self.btn_gen = QPushButton('⚡ GENERATE PROMPT')
        self.btn_gen.setMinimumHeight(50)
        self.btn_gen.clicked.connect(self.generate_python_logic)
        self.btn_copy = QPushButton('📋 COPY')
        self.btn_copy.setMinimumHeight(50)
        self.btn_copy.clicked.connect(self.copy_to_clipboard)
        btn_layout.addWidget(self.btn_clear)
        btn_layout.addWidget(self.btn_gen)
        btn_layout.addWidget(self.btn_copy)
        self.layout.addLayout(btn_layout)
        self.scroll.setWidget(content_widget)
        main_layout.addWidget(self.scroll)
        self.setLayout(main_layout)
    def update_rgb_button(self):
        # ***<module>.SunoGeneratorTab.update_rgb_button: Failure: Compilation Error
        self.hue = (self.hue + 5) % 360
        color = QColor.fromHsv(self.hue, 255, 255)
        rgb = f'rgb({color.red()}, {color.green()}, {color.blue()})'
        self.btn_structure.setStyleSheet(f'\n            QPushButton {{\n                background-color: {rgb};\n                color: black;\n                font-weight: bold;\n                border: 2px solid white;\n                border-radius: 10px;\n                font-size: 14px;\n            }}\n        ')
    def open_structure_builder(self):
        dlg = StructureBuilderDialog(self, self.custom_structure)
        if dlg.exec_():
            self.custom_structure = dlg.structure
            if self.custom_structure:
                self.btn_structure.setText(f'✅ ប្លង់បទ: {len(self.custom_structure)} ផ្នែក (Custom Active)')
            else:
                self.btn_structure.setText('🎛️ បង្កើតប្លង់បទ (Custom Structure)')
    def open_rhyme_helper(self):
        dlg = RhymeHelperDialog(self)
        dlg.exec_()
    def open_special_tags_dialog(self):
        dlg = SpecialTagsDialog(self)
        if dlg.exec_():
            tags, songs = dlg.get_data()
            if tags:
                self.special_rules.append({'tags': tags, 'songs': songs})
                QMessageBox.information(self, 'Tags Added', f'Added {len(tags)} tags for songs: {songs}')
    def reset_special_tags(self):
        self.special_rules = []
        QMessageBox.information(self, 'Tags Reset', 'All special tags have been cleared.')
    def randomize_special_tags(self):
        topic = self.topic_input.text().lower()
        try:
            count = self.song_count_input.value()
        except:
            count = 10
        if count < 1:
            return None
        else:
            selected_tags = []
            sad_keywords = ['sad', 'cry', 'pain', 'break', 'alone', 'hurt', 'sorry', 'miss', 'ឈឺ', 'ទឹកភ្នែក', 'បែក', 'ឯកា', 'ស្តាយ', 'យំ']
            hype_keywords = ['party', 'dance', 'club', 'remix', 'fun', 'happy', 'edm', 'សប្បាយ', 'រាំ', 'ក្លឹប', 'ញាក់']
            love_keywords = ['love', 'sweet', 'heart', 'kiss', 'wedding', 'crush', 'ស្រឡាញ់', 'ស្នេហា', 'បេះដូង', 'រៀបការ']
            if any((k in topic for k in sad_keywords)):
                selected_tags = ['[Spoken Word]', '[Silence]']
            else:
                if any((k in topic for k in hype_keywords)):
                    selected_tags = ['[Drop]', '[Hook]']
                else:
                    if any((k in topic for k in love_keywords)):
                        selected_tags = ['[Spoken Word]', '[Hook]']
                    else:
                        all_tags = ['[Spoken Word]', '[Silence]', '[Drop]', '[Hook]']
                        selected_tags = random.sample(all_tags, k=random.randint(1, 2))
            num_targets = max(1, int(count * 0.3))
            target_songs = sorted(random.sample(range(1, count + 1), k=num_targets))
            songs_str = ', '.join(map(str, target_songs))
            self.special_rules.append({'tags': selected_tags, 'songs': songs_str})
            QMessageBox.information(self, 'Random Tags Applied', f"🎯 Vibe Detected based on \'{self.topic_input.text()}\'\n✅ Tags: {', '.join(selected_tags)}\n🎵 Applied to Songs: {songs_str}")
    def clear_all_inputs(self):
        self.country_input.setCurrentIndex(0)
        self.rhyme_input.setCurrentIndex(0)
        self.syllable_input.setValue(0)
        self.topic_input.clear()
        self.song_count_input.setValue(10)
        self.rb_m.setChecked(True)
        self.tone_input.setCurrentIndex(0)
        self.style_input.setText('Pop Ballad')
        self.chk_bass.setChecked(False)
        self.chk_manual_style.setChecked(False)
        self.special_rules = []
        self.custom_structure = []
        self.btn_structure.setText('🎛️ បង្កើតប្លង់បទ (Custom Structure)')
        for guest in self.guests:
            guest['name'].setCurrentIndex(0)
            guest['songs'].clear()
            for chk in guest['checks'].values():
                chk.setChecked(False)
        self.output_text.clear()
        QMessageBox.information(self, 'Reset Done', 'All inputs have been cleared! Ready for new song.')
    def auto_detect_language(self):
        text = self.topic_input.text()
        if not text:
            return None
        else:
            if re.search('[\\u1780-\\u17FF]', text):
                self.country_input.setCurrentText('Khmer')
            else:
                if re.search('[\\uAC00-\\uD7AF]', text):
                    self.country_input.setCurrentText('Korean')
                else:
                    if re.search('[\\u3040-\\u30FF]', text):
                        self.country_input.setCurrentText('Japanese')
                    else:
                        if re.search('[\\u4E00-\\u9FFF]', text):
                            self.country_input.setCurrentText('Chinese')
                        else:
                            if re.search('[a-zA-Z]', text):
                                self.country_input.setCurrentText('English')
    def translate_topic(self):
        text = self.topic_input.text()
        if not text:
            return None
        else:
            try:
                from googletrans import Translator
                translator = Translator()
                translated = translator.translate(text, src='km', dest='en')
                self.topic_input.setText(translated.text)
            except ImportError:
                QMessageBox.warning(self, 'Missing Library', 'Please install googletrans:\npip install googletrans==4.0.0-rc1')
            except Exception as e:
                QMessageBox.warning(self, 'Translation Error', f'Failed: {str(e)}')
    def apply_theme(self, is_dark):
        # ***<module>.SunoGeneratorTab.apply_theme: Failure: Compilation Error
        scroll_val = 0
        if hasattr(self, 'scroll') and isinstance(self.scroll, QScrollArea):
                scroll_val = self.scroll.verticalScrollBar().value()
        font = QApplication.font()
        family = font.family()
        size = font.pointSize()
        if is_dark:
            self.setStyleSheet(f'\n                QWidget {{ background-color: #2b2b2b; color: white; font-family: \'{family}\'; font-size: {size}pt; }}\n                QLineEdit, QComboBox, QSpinBox {{ \n                    background-color: #1e1e1e; \n                    color: #00FF00; \n                    border: 1px solid #555; \n                    padding: 5px; \n                }}\n                QGroupBox {{ \n                    border: 1px solid #555; \n                    margin-top: 10px; \n                    font-weight: bold; \n                    color: #00E5FF; \n                }}\n                QGroupBox::title {{ subcontrol-origin: margin; subcontrol-position: top left; padding: 0 5px; }}\n                QScrollArea {{ border: none; }}\n            ')
        else:
            self.setStyleSheet(f'\n                QWidget {{ background-color: #f0f0f0; color: black; font-family: \'{family}\'; font-size: {size}pt; }}\n                QLineEdit, QComboBox, QSpinBox {{ \n                    background-color: #ffffff; \n                    color: #000000; \n                    border: 1px solid #ccc; \n                    padding: 5px; \n                }}\n                QGroupBox {{ \n                    border: 1px solid #ccc; \n                    margin-top: 10px; \n                    font-weight: bold; \n                    color: #0078d7; \n                }}\n                QGroupBox::title {{ subcontrol-origin: margin; subcontrol-position: top left; padding: 0 5px; }}\n                QScrollArea {{ border: none; }}\n            ')
        if hasattr(self, 'scroll'):
            self.scroll.verticalScrollBar().setValue(scroll_val)
    def generate_python_logic(self):
        # ***<module>.SunoGeneratorTab.generate_python_logic: Failure: Different bytecode
        try:
            main_country = self.country_input.currentText()
            topic = self.topic_input.text() if self.topic_input.text() else 'Love Story'
            manual_style = self.style_input.text()
            try:
                input_count = self.song_count_input.value()
            except:
                input_count = 10
            side_b_start = input_count + 1
            side_b_end = input_count * 2
            try:
                tone_raw = self.tone_input.currentText().split('(')[0].strip()
                tone_tag = '' if tone_raw == 'Normal' else f' ({tone_raw} Tone)'
            except:
                tone_tag = ''
            pronoun_rule = ''
            vocal_setting = ''
            is_khmer = 'Khmer' in main_country
            if self.rb_m.isChecked():
                base_gender = 'Male'
                vocal_setting = f'[Male Vocal{tone_tag}]'
                if is_khmer:
                    pronoun_rule = '- **Male Singer Logic:** You MUST use \'Bong\' (បង) for self and \'Oun\' (អូន) for her.'
                else:
                    pronoun_rule = '- **Male Singer Logic:** Use \'I\' for self and \'You/She\' for her.'
            else:
                if self.rb_f.isChecked():
                    base_gender = 'Female'
                    vocal_setting = f'[Female Vocal{tone_tag}]'
                    if is_khmer:
                        pronoun_rule = '- **Female Singer Logic:** You MUST use \'Oun\' (អូន) for self and \'Bong\' (បង) for him.'
                    else:
                        pronoun_rule = '- **Female Singer Logic:** Use \'I\' for self and \'You/He\' for him.'
                else:
                    if self.rb_mf.isChecked():
                        base_gender = 'Male + Female'
                        vocal_setting = f'[Duet Male ft Female{tone_tag}]'
                        if is_khmer:
                            pronoun_rule = '- **Duet Logic:** Male uses \'Bong\', Female uses \'Oun\'. Switch naturally.'
                        else:
                            pronoun_rule = '- **Duet Logic:** Male uses \'I/He\', Female uses \'I/She\'. Switch naturally.'
                    else:
                        if self.rb_mm.isChecked():
                            base_gender = 'Male'
                            vocal_setting = f'[Duet Male ft Male{tone_tag}]'
                            if is_khmer:
                                pronoun_rule = '- **Male Duet Logic:** Both use \'Bong\' or \'Knhom\'.'
                            else:
                                pronoun_rule = '- **Male Duet Logic:** Both use \'I\' or \'We\'.'
                        else:
                            if self.rb_ff.isChecked():
                                base_gender = 'Female'
                                vocal_setting = f'[Duet Female ft Female{tone_tag}]'
                                if is_khmer:
                                    pronoun_rule = '- **Female Duet Logic:** Both use \'Oun\' or \'Knhom\'.'
                                else:
                                    pronoun_rule = '- **Female Duet Logic:** Both use \'I\' or \'We\'.'
                            else:
                                base_gender = 'Vocal'
                                vocal_setting = f'[Vocal{tone_tag}]'
                                pronoun_rule = '- **Gender Logic:** Adjust pronouns naturally.'
            bass_txt = ', Heavy 808 Bass, Thumping Kick' if self.chk_bass.isChecked() else ''
            expanded_style = MUSIC_ENGINE.get(manual_style, manual_style) + bass_txt
            style_lower = expanded_style.lower()
            has_rap = any((x in style_lower for x in ['rap', 'hip hop', 'trap', 'drill', 'r&b']))
            tags_line = ''
            tags_rule_block = ''
            format_header = '5. **Format:**'
            syllables = self.syllable_input.value()
            khmer_flow_rule = 'Write **5 to 6 words** per line.'
            if syllables > 0:
                verse_lines = f'   (Line 1 - {syllables} syllables)\n   (Line 2 - {syllables} syllables)\n   (Line 3 - {syllables} syllables)\n   (Line 4 - {syllables} syllables)'
                khmer_flow_rule = f'Write exactly **{syllables} words/syllables** per line.'
            else:
                if 'Khmer' in main_country:
                    verse_lines = '   (Line 1 - Short 3-5 words)\n   (Line 2 - Short 3-5 words)\n   (Line 3 - Short 3-5 words)\n   (Line 4 - Short 3-5 words)'
                else:
                    verse_lines = '   (Line 1 - Standard length, expressive)\n   (Line 2 - Standard length, expressive)\n   (Line 3 - Standard length, expressive)\n   (Line 4 - Standard length, expressive)'
            if self.special_rules:
                tags_line = '   [⚠️ INSERT SPECIAL TAGS HERE IF APPLICABLE: [Drop] 🔥 / [Silence] 🔇 / [Spoken Word] 🗣️]'
                tags_rule_block = '5. 🏷️ **SPECIAL TAGS RULE (MANDATORY):**\n   - If the Tracklist mentions tags (e.g. `[Drop] 🔥`, `[Silence] 🔇`), you **MUST** include them in the lyrics.\n   - **STRICT FORMAT (Copy this style):**\n     - `[Spoken Word] 🗣️ [Man 1 talking] \"Dialogue here...\"`\n     - `[Silence] 🔇 [Stop music for 1 second]`\n     - `[Drop] 🔥 [Aggressive Instrumental / Beat Drop]`\n     - `[Hook] 🪝 [Catchy Melody with Harmonies]`\n   - **Placement:** Insert them where they fit best (Intro, Pre-Chorus, or Bridge).'
                format_header = '6. **Format:**'
            if self.custom_structure:
                structure_block = ''
                v_count = 0
                r_count = 0
                for part in self.custom_structure:
                    if part == 'Intro':
                        structure_block += '   [Intro]\n   [Atmospheric Build-up]\n\n'
                    else:
                        if part == 'Verse':
                            v_count += 1
                            structure_block += f'   [Verse {v_count}: {main_country} + {base_gender} + {main_country} Vocal]\n'
                            structure_block += '   [Soft / Calm Flow - Storytelling]\n'
                            structure_block += f'{verse_lines}\n\n'
                        else:
                            if part == 'Pre-Chorus':
                                structure_block += f'   [Pre-Chorus: {main_country} + {base_gender} + {main_country} Vocal]\n\n'
                            else:
                                if part == 'Chorus':
                                    structure_block += f'   [Chorus: {main_country} + {base_gender} + {main_country} Vocal]\n   (Hook - Catchy & Repetitive)\n\n'
                                else:
                                    if part == 'Bridge':
                                        structure_block += f'   [Bridge: {main_country} + {base_gender} + {main_country} Vocal]\n   (Emotional Climax)\n\n'
                                    else:
                                        if part == 'Rap':
                                            r_count += 1
                                            structure_block += f'   [Rap Verse {r_count}: {main_country} + {base_gender} + {main_country} Flow]\n   (Fast Flow & Storytelling)\n\n'
                                        else:
                                            if part == 'Instrumental':
                                                structure_block += '   [Instrumental Solo / Melodic Interlude]\n\n'
                                            else:
                                                if part == 'Drop':
                                                    structure_block += '   [Drop] 🔥\n   [High Energy Beat]\n\n'
                                                else:
                                                    if part == 'Outro':
                                                        structure_block += '   [Outro]\n   [Fade Out]\n'
            else:
                if has_rap:
                    structure_block = f'   [Intro] \n   [Long Atmospheric Build-up]\n   \n   [Verse 1: {main_country} + {base_gender} + {main_country} Vocal]\n   [Soft / Calm Flow - Storytelling]\n{verse_lines}\n   \n   [Pre-Chorus: {main_country} + {base_gender} + {main_country} Vocal]\n   \n{tags_line}\n   [Chorus: {main_country} + {base_gender} + {main_country} Vocal]\n   \n   [Bridge: {main_country} + {base_gender} + {main_country} Vocal]\n   (Slow Build-up to Climax)\n   \n   [Instrumental Solo / Beat Drop]\n   \n   [Rap Verse 3: {main_country} Flow] \n   (Fast Flow Finale - High Energy)\n   \n   [Chorus: {main_country} + {base_gender} + {main_country} Vocal]\n   (Repeat with Ad-libs)\n   \n   [Outro] \n   [Long Fade Out]'
                else:
                    structure_block = '   [Intro] \n   [Long Atmospheric Build-up]\n   \n   [Verse 1: ' % (f'{main_country} + {base_gender} + {main_country} Vocal]\n   [Soft / Calm Voice - Storytelling]\n{verse_lines}\n   \n   [Pre-Chorus: {main_country} + {base_gender} + {main_country} Vocal]\n   \n{tags_line}\n   [Chorus: {main_country} + {base_gender} + {main_country} Vocal]\n   \n   [Bridge: {main_country} + {base_gender} + {main_country} Vocal]\n   (Emotional Climax - High Notes)\n   \n   [Instrumental Solo / Melodic Interlude]\n   (Allow music to breathe for 20-30 seconds)\n   \n   [Verse 3: {main_country} Vocal]\n   (Final resolution of the story)\n   \n   [Chorus: {main_country} + {base_gender} + {main_country} Vocal]\n   (Repeat x2 with Ad-libs)\n   \n   [Outro] \n   [Long Fade Out]')
            if self.chk_manual_style.isChecked():
                style_line_instruction = f'Style: [{expanded_style}]'
                strict_style_rule = '   Style: [Copy the Music Style EXACTLY from above]'
            else:
                style_line_instruction = f'Style: [{expanded_style}] - [Specific Vibe]'
                strict_style_rule = f'   Style: [{expanded_style} - Add Specific Vibe]'
            track_rules = ''
            guest_map = {}
            for guest in self.guests:
                g_name = guest['name'].currentText().strip()
                g_songs_str = guest['songs'].text().strip()
                if g_name and g_songs_str:
                    selected_parts = []
                    for part_name, chk_box in guest['checks'].items():
                        if chk_box.isChecked():
                            selected_parts.append(f'[{part_name}]')
                    parts_str = ' '.join(selected_parts) if selected_parts else ''
                    try:
                        target_songs = [int(s) for s in re.split('[ ,]+', g_songs_str) if s.isdigit()]
                        for num in target_songs:
                            if 1 <= num <= input_count:
                                    if num not in guest_map:
                                        guest_map[num] = []
                                    guest_map[num].append(f'{g_name} {parts_str}')
                    except:
                        pass
            for i in range(1, input_count + 1):
                num_str = f'{i:02d}'
                guests_str = ' + '.join(guest_map[i]) if i in guest_map else ''
                special_tags_str = ''
                for rule in self.special_rules:
                    t_songs = rule['songs'].lower()
                    apply = False
                    if 'all' in t_songs:
                        apply = True
                    else:
                        try:
                            nums = [int(x.strip()) for x in t_songs.replace('.', ',').split(',') if x.strip().isdigit()]
                            if i in nums:
                                apply = True
                        except:
                            pass
                    if apply:
                        special_tags_str += ' ' + ' '.join(rule['tags'])
                title_instruction = f'[{main_country} Title]'
                if guests_str:
                    title_instruction = f'[Creative Metaphorical Title in {main_country} Script] - [Creative Title in Guest Script] (NO ENGLISH)'
                    mix_info = f'[{main_country} Original Story] + [{guests_str}]{special_tags_str}'
                else:
                    title_instruction = f'[Creative Metaphorical Title in {main_country} Script] (DO NOT USE TOPIC NAME, CREATE NEW TITLE)'
                    mix_info = f'[{main_country} Original Story]{special_tags_str}'
                track_rules += f'   Song {num_str}: {mix_info}\n'
            tags_summary_str = ''
            if self.special_rules:
                tags_summary_str = '\nSPECIAL TAGS APPLIED:\n'
                for rule in self.special_rules:
                    tags_summary_str += f"- Songs [{rule['songs']}]: {' '.join(rule['tags'])}\n"
            rhyme_mode = self.rhyme_input.currentText().split('(')[0].strip()
            if 'Khmer' in main_country:
                language_rule = f'4. ✍️ **KHMER POETRY RULE:**\n   - **MUST RHYME (Chong Joun):** The last word of line 1 must rhyme with the second word of line 2.\n   - **Example:** (Line 1 ...ពាក្យ មួយ) -> (Line 2 ...ជួយ ...)\n   - **Flow:** {khmer_flow_rule} Must read like a **POEM**.\n   - **NO BOLDING:** Do NOT use bold text (**) for rhymes. Just plain text. (e.g. \"មើល\" NOT \"**មើល**\")'
            else:
                rhyme_instruction = 'Use natural rhymes (AABB, ABAB) suitable for the genre.'
                if rhyme_mode == 'AABB':
                    rhyme_instruction = 'Strictly use **AABB** rhyme scheme (Couplet).'
                else:
                    if rhyme_mode == 'ABAB':
                        rhyme_instruction = 'Strictly use **ABAB** rhyme scheme (Alternate).'
                    else:
                        if rhyme_mode == 'AAAA':
                            rhyme_instruction = 'Strictly use **AAAA** rhyme scheme (Monorhyme).'
                language_rule = f'4. ✍️ **{main_country.upper()} LYRIC RULE:**\n   - **Language:** Write strictly in **{main_country}**.\n   - **Rhyme Scheme:** Use natural rhymes (AABB, ABAB) suitable for the genre.\n   - **Rhyme Scheme:** {rhyme_instruction}\n   - **Flow:** Ensure lyrics fit the 4/4 rhythm. Avoid awkward phrasing.'
            template = '🔻 PART 1: SETUP\nSTORY TOPIC: ['.join(f'{topic}]\nMUSIC STYLE: [{expanded_style}]\nVOCALS: [{vocal_setting}]{tags_summary_str}\nTARGET DURATION: [04:00 - 05:00 Minutes]\n\n🔻 PART 2: STRICT COMMAND (COPY ALL)\n(System Instruction: You are a Backend Lyric Generator. Output ONLY raw text inside a Code Block.)\n\nTask: Generate {input_count} EXTENDED SONGS based on the Setup.\n**ANTHOLOGY RULE:** - Each song must be a **STANDALONE STORY** (One song = One complete story).\n- Do NOT create a continuous serial drama. Song 02 is a NEW story (same topic), not a sequel to Song 01.\n**DEEP MEANING RULE:** - You must understand the \"{topic}\" deeply. Do not write surface-level lyrics.\n- If sad, make it heartbreaking. If happy, make it euphoric. Use metaphors and strong imagery.\n\n**🧠 CREATIVITY & VARIETY (CRITICAL):**\n- **BRAINSTORMING:** Analyze the Topic \"{topic}\" and create {input_count} UNIQUE storylines/angles.\n- **NO REPETITION:** Each song must explore a DIFFERENT aspect. (e.g. Song 01 = Regret, Song 02 = Acceptance, Song 03 = Moving On).\n- **AVOID CLICHÉS:** Do not use the same words or rhymes across songs.\n\n**🔊 VOCAL DYNAMICS (ANTI-SCREAMING):**\n- **CONTROL THE ENERGY:** Do NOT sing with full power/screaming all the time.\n- **Verse:** Use [Soft], [Whisper], or [Calm] tone.\n- **Chorus:** Use [Emotional], [Melodic].\n- **Bridge:** [Power Note] or [High Pitch] only here.\n\nNUMBERING RULE: Number sequentially 01 to {track_rules}\n\n**LYRICS STRUCTURE & RULES (STRICTLY FOLLOW):**\n1. 🟥 **GLOBAL BAN ON PARENTHESES `()`:** - **CRITICAL:** DO NOT use parentheses `()` anywhere. \n   - **MUST USE:** Square Brackets `[]` for everything.\n   - Example: `[Fade out]` NOT `(Fade out)`.\n\n2. 🚫 **PURE NATIVE SCRIPT ONLY (NO ROMANIZATION):**\n   - **CRITICAL:** Output ONLY the raw native script (Khmer, Korean, Chinese, etc.).\n   - **ABSOLUTELY NO ROMANIZATION:** Do NOT write the pronunciation/transliteration in brackets.\n   - **BAD:** `사랑해 [Saranghae]` or `我爱你 [Wo Ai Ni]`\n   - **GOOD:** `사랑해` or `我爱你` (Raw Script ONLY)\n   - **NO ENGLISH:** Do not translate lyrics.\n\n3. 👫 **GENDER & PRONOUNS:**\n   {pronoun_rule}\n\n{input_count} times)\n\n⚠️ STEP 2: GENERATE METADATA (HUMAN READABLE)\nAFTER the {input_count}th song, provide:\n\nSONG TITLES PAIRING LIST:\n(Create a table with two columns:\n \"Side A: Story Arc 01-{input_count:02d}\" | \"Side B: Alternatives {side_b_start:02d}\")\n*Rule for Side B:* 1. Create NEW Khmer Titles that have the SAME MEANING as Side A.\n2. **MATCHING SCRIPT RULE:** Side B MUST use the **SAME Guest Script Language** as Side A.\n   - Example: If Side A is [Khmer + Korean], Side B MUST be [New Khmer + New Korean].\n   - Example: If Side A is [Khmer + English], Side B MUST be [New Khmer + New English].\n3. Format: [New Khmer Title] - [New Guest Script Title].\n\nYOUTUBE DATA:\nVideo Title: Create ONE unified \"Master Title\" that summarizes the core emotion of all {input_count} songs (Do not list song titles).\nDescription: A short summary of the full anthology.\n20 Keywords: Comma-separated tags in {main_country} language ONLY (No English translations unless requested).\n20 Hashtages: Comma-separated hashtags in {main_country} language NOLY (No English) \n')
            self.output_text.setPlainText(template)
            self.btn_gen.setText('✅ GENERATED!')
            QTimer.singleShot(1000, lambda: self.btn_gen.setText('⚡ GENERATE PROMPT'))
        except Exception as e:
            self.output_text.setPlainText(f'⚠️ ERROR: {str(e)}')
    def copy_to_clipboard(self):
        self.output_text.selectAll()
        self.output_text.copy()
        self.btn_copy.setText('COPIED! ✅')
        QTimer.singleShot(2000, lambda: self.btn_copy.setText('📋 COPY'))
LOVE_TOPICS_DATA = '--- 💔 ក្រុមទី ១: ស្នេហាឈឺចាប់ & បែកបាក់ (Heartbreak) ---\n1. គ្មានអូនបងស្លាប់ (Living Death)\n2. ស្លាប់ទាំងរស់ព្រោះស្រណោះអូន (Dying Inside)\n3. ទឹកភ្នែកកូនប្រុស (Man\'s Tears)\n4. គេល្អជាងបងគ្រប់យ៉ាង (He is Better Than Me)\n5. អូនដើរចេញចុះបើគេល្អ (Go to Him)\n6. សំបុត្រអញ្ជើញទឹកភ្នែក (Wedding Invitation Tears)\n7. ឈឺចាប់ដែលត្រូវចាំ (Painful Memory)\n8. ស្នេហាគ្រាដំបូងឈឺចាប់បំផុត (First Love Hurts Most)\n9. មនុស្សកំដរអារម្មណ៍ (Emotional Rebound)\n10. ស្រឡាញ់គេម្នាក់ឯងឈឺចាប់ម្នាក់ឯង (One-sided Pain)\n11. កង់សាគួរ (Spare Tire)\n12. ស្មោះប៉ុណ្ណាក៏គេមិនយក (Loyalty Means Nothing)\n13. ភ្លៀងធ្លាក់ក្នុងបេះដូង (Rain in My Heart)\n14. ស្នាមរបួសចាស់មិនទាន់ជា (Old Wounds)\n15. ហត់នឹងការកុហក (Tired of Lies)\n16. សុំទោសដែលបងក្រ (Sorry I\'m Poor)\n17. ទឹកភ្នែកជូតក្បាលជង្គង់ (Wiping Tears on Knees)\n18. ចាញ់បោកពាក្យផ្អែម (Fooled by Sweet Words)\n19. ស្នេហ៍មិនស្មោះ (Unfaithful Love)\n20. ថ្ងៃបែកគ្នា (Breakup Day)\n\n--- 🤫 ក្រុមទី ២: លួចស្រឡាញ់ (Secret Crush) ---\n21. លួចស្រឡាញ់អ្នកជិតខាង (Crush on Neighbor)\n22. ស្រឡាញ់មិត្តភក្តិខ្លួនឯង (Friendzone)\n23. មិនហ៊ានសារភាព (Too Shy to Confess)\n24. ស្នេហ៍តាម Online (Online Crush)\n25. ស្រឡាញ់រៀមច្បង (Crush on Senior)\n26. ឃើញគេមានគូអួលដើមក (Seeing Crush Taken)\n27. ចង់ត្រឹមឃើញមុខ (Just Want to See You)\n28. ផ្ញើសារមិនតប (Unanswered Text)\n29. សង្សារក្នុងសុបិន (Dream Lover)\n30. លួចមើលពីចម្ងាយ (Watching from Afar)\n31. ឆ្កែវត្តដេកគិតផ្កា (Dog Dreaming of Flower)\n32. ត្រឹមជាមនុស្សម្នាក់ក្នុងចិត្តអូន (Just Someone in Your Heart)\n33. ស្តាប់បទចម្រៀងនឹកដល់អូន (Thinking of You Song)\n34. ចង់ប្រើពាក្យថាសង្សារ (Wanna Be Your BF)\n35. ហាមចិត្តមិនបាន (Can\'t Stop Loving)\n36. កុំល្អចំពោះបងពេក (Don\'t Be Too Nice)\n37. ស្នេហ៍គ្រាដំបូងនៅវិទ្យាល័យ (High School Crush)\n38. អង្គុយចាំមើលផ្លូវ (Waiting by the Road)\n39. ស្នាមញញឹមអូនសម្លាប់បង (Your Smile Kills Me)\n40. ធ្វើមិត្តមិនបានធ្វើសង្សារមិនកើត (Stuck in Between)\n\n--- ✈️ ក្រុមទី ៣: ស្នេហាឆ្លងដែន (Long Distance) ---\n41. នឹកមនុស្សឆ្ងាយ (Missing Someone Far Away)\n42. សន្យាមុនទៅកូរ៉េ (Promise Before Korea)\n43. ផ្ញើរូបតាម Messenger (Sending Photos via Chat)\n44. បាយកកចាំប្តី (Cold Rice Waiting for Husband)\n45. ឯកានៅស្រុកគេ (Lonely Abroad)\n46. ទូរស័ព្ទជាតំណាង (Phone is Our Link)\n47. កុំភ្លេចសន្យាយើង (Don\'t Forget Our Promise)\n48. រង់ចាំថ្ងៃជួប (Waiting for Reunion)\n49. ខ្លាចអូនប្រែចិត្ត (Afraid You Change)\n50. បុណ្យភ្ជុំចាំអូន (Waiting at Pchum Ben)\n51. នឹកផ្ទះនឹកអូន (Miss Home Miss You)\n52. ស្នេហាឆ្លងទ្វីប (Intercontinental Love)\n53. រាប់ថ្ងៃរាប់ខែ (Counting Days)\n54. វីដេអូខលទាំងទឹកភ្នែក (Crying Video Call)\n55. ជូនអូននៅព្រលានយន្តហោះ (Airport Goodbye)\n56. សំបុត្រមួយច្បាប់ចុងក្រោយ (The Last Letter)\n57. ផ្ញើក្ដីនឹកតាមខ្យល់ (Sending Love via Wind)\n58. ដេកឱបខ្នើយកើយដៃ (Sleeping Alone)\n59. ត្រឡប់មកវិញបានទេ (Please Come Back)\n60. ចាំមួយជីវិត (Waiting Forever)\n\n--- 🥀 ក្រុមទី ៤: ស្តាយក្រោយ & អតីតកាល (Regret) ---\n61. សង្សារចាស់ (Ex-Lover)\n62. ដើរកាត់កន្លែងចាស់ (Passing Old Spots)\n63. ស្តាយក្រោយរកអ្វីប្រៀបគ្មាន (Unimaginable Regret)\n64. បងខុសហើយ (I Was Wrong)\n65. ផឹកស្រានឹកអូន (Drunk Missing You)\n66. ឃើញអូនដើរជាមួយគេ (Seeing You with Him)\n67. ចង់បន្លំធ្វើជាមិនស្គាល់ (Pretending Not to Know)\n68. លេខទូរស័ព្ទចាស់ (Old Phone Number)\n69. អូនភ្លេចបងអស់ហើយ (You Forgot Me)\n70. បេះដូងនៅកន្លែងដើម (Heart Stays Same)\n71. អតីតកាលដែលមិនអាចបំភ្លេច (Unforgettable Past)\n72. ឈឺជាងគេគឺបង (I Hurt the Most)\n73. សុំពេលថែអូនត្រឹមមួយថ្ងៃ (One More Day)\n74. វិលវិញមកអូន (Come Back Baby)\n75. កំហុសបងធំណាស់ (My Mistake is Big)\n76. គេងមិនលក់នឹកអតីត (Sleepless Memories)\n77. បើមេឃមានភ្នែក (If Sky Had Eyes)\n78. ស្នាមថើបចុងក្រោយ (Last Kiss)\n79. រូបថតអនុស្សាវរីយ៍ (Memory Photos)\n80. យល់សប្តិឃើញអូន (Dreaming of You)\n\n--- 💖 ក្រុមទី ៥: ស្នេហាផ្អែមល្ហែម (Sweet & Romantic) ---\n81. គូព្រេងមិនព្រាត់ (Soulmates)\n82. កូនក្រមុំបង (My Bride)\n83. អរគុណដែលចូលមកក្នុងជីវិតបង (Thanks for Coming into My Life)\n84. ស្រឡាញ់អូនដល់ចាស់ (Love You Till Old)\n85. ពិភពលោកនេះមានតែពីរនាក់ (Just Us Two)\n86. ស្នេហាគ្មានលក្ខខណ្ឌ (Unconditional Love)\n87. កាន់ដៃគ្នាដល់ទីបញ្ចប់ (Holding Hands Till End)\n88. សម្រស់អូនស្អាតជាងផ្កា (Prettier Than Flowers)\n89. ម្ចាស់បេះដូង (Owner of My Heart)\n90. សុភមង្គលពិត (True Happiness)\n91. ផ្ទះតូចតែមានកក់ក្តៅ (Small House Warm Heart)\n92. ជូនអូនទៅសាលា (Walking You to School)\n93. ញ៉ែគ្នាលេងៗក្លាយជាមែនទែន (Flirting Turned Real)\n94. កាដូថ្ងៃនៃក្តីស្រឡាញ់ (Valentine Gift)\n95. នាំអូនដើរលេង (Date Night)\n96. ស្នេហ៍បរិសុទ្ធ (Pure Love)\n97. មិនអាចខ្វះអូន (Can\'t Live Without You)\n98. ធ្វើម្ហូបឱ្យអូនញ៉ាំ (Cooking for You)\n99. បងសន្យាថានឹងមើលថែអូន (I Promise to Care)\n100. បេះដូងមួយនេះសម្រាប់តែអូន (This Heart is Only for You)\n'
MUSIC_STYLES_DATA = '--- 🇰🇭 ក្រុមទី ១: ខ្មែរ & អាស៊ី (Khmer & Asian Fusion) ---\n1. Khmer Romvong, Modern Drums, Upbeat\n2. Khmer Saravan, Groovy Bass, Funky\n3. Khmer Kantrem, Fast Tempo, Traditional Fiddle\n4. Khmer Madizone, Slow Dance, Romantic\n5. Khmer Wedding Music, Traditional Flute, Soft\n6. Khmer Lam Leav, Acoustic Guitar, Relaxing\n7. Khmer Chapei Fusion, Hip Hop Beat\n8. Khmer Oldies, 60s Sinn Sisamouth Style, Rock and Roll\n9. Khmer Ballad, Tro (Violin), Sad Emotion\n10. Asian Pop, Pentatonic Scale, Cute Vibe\n11. Chinese Guqin, Trap Beat, Atmospheric\n12. Japanese City Pop, 80s Vibe, Funky\n13. Korean R&B, Smooth, Soft K-Pop\n14. Bollywood Sad Song, Sarangi, Cinematic\n15. Thai Pop Rock, Emotional, Guitar Solo\n16. Indo Malay Pop, Slow Beat, Melodic\n17. Traditional Khmer Mohori, Orchestral\n18. Peacock Dance Style, Fast Drum, Energetic\n19. Khmer Folk Song, Acoustic Guitar, Village Vibe\n20. Cambodian Rock, 70s Psychedelic Rock\n\n--- 🎹 ក្រុមទី ២: មនោសញ្ចេតនា & ព្យាណូ (Sad & Ballad) ---\n21. Sad Piano Ballad, Cello, Emotional\n22. Power Ballad, Strong Vocals, Epic Build-up\n23. Cinematic Orchestral, Strings, Tearful\n24. Acoustic Pop, Soft Guitar, Heartbreak\n25. Slow Jam, Sexy Saxophone, Romantic\n26. Sentimental Waltz, 3/4 Time Signature\n27. Dark Pop, Minor Key, Haunting\n28. Piano Solo, Rain Sounds, Lo-fi\n29. Epic Love Song, Drums, Violin\n30. Soul Ballad, Gospel Choir backing\n31. Minimalist Piano, Whisper Vocals\n32. Orchestral Pop, Disney Style\n33. Sad Indie Folk, Bon Iver Style\n34. Bedroom Pop, Dreamy, Reverb\n35. Ethereal, Angelic Vocals, Harp\n36. Melancholic Jazz, Slow Tempo\n37. Unplugged, Raw Vocals, No Autotune\n38. Breakup Song, Acoustic Guitar Strumming\n39. Tearjerker, High Notes, Emotional\n40. Ambient Chill, Soft Pad, Relaxing\n\n--- 🎤 ក្រុមទី ៣: R&B, Hip Hop & Rap ---\n41. 90s R&B, Smooth Bass, Finger Snaps\n42. Trap Soul, Bryson Tiller Style, Deep Bass\n43. Melodic Rap, Auto-tune, Catchy\n44. Old School Hip Hop, Boom Bap Beat\n45. Drill Beat, Dark, Aggressive Rap\n46. Lo-fi Hip Hop, Chill, Study Beat\n47. West Coast G-Funk, Synthesizer\n48. Jazz Rap, Saxophone Sample\n49. Cloud Rap, Dreamy, Echo\n50. Neo-Soul, Erykah Badu Style, Groovy\n51. Contemporary R&B, The Weeknd Style\n52. Gangsta Rap, Hard Drums, Street Vibe\n53. Pop Rap, Uplifting, Radio Hit\n54. Reggaeton, Dancehall, Party Vibe\n55. Afrobeat, Percussion, Chill\n56. Emo Rap, Sad Guitar Loop\n57. Funk, Slap Bass, Bruno Mars Style\n58. Disco Remix, 70s Vibe, Glitter\n59. Miami Bass, Fast Tempo, Club\n60. Alternative R&B, Frank Ocean Style\n\n--- 🎸 ក្រុមទី ៤: Acoustic & Rock ---\n61. Fingerstyle Guitar, Soft, Folk\n62. Soft Rock, Eagles Style, Harmony\n63. Pop Punk, Fast Drums, High Energy\n64. Alternative Rock, Distorted Guitar\n65. Indie Rock, Clean Guitar, Upbeat\n66. Slow Rock, Power Drums, Guitar Solo\n67. Grunge, Nirvana Style, Raw Energy\n68. Country, Acoustic Guitar, Storytelling\n69. Folk Rock, Harmonica, Bob Dylan Style\n70. Hard Rock Ballad, Scorpions Style\n71. Ukulele Pop, Happy, Sunshine\n72. Campfire Song, Acoustic, Hand Claps\n73. Blues Rock, Electric Guitar, Soulful\n74. Surf Rock, Reverb Guitar, Beach Vibe\n75. Post-Rock, Instrumental, Cinematic\n76. Emo Rock, Screaming, Emotional\n77. Acoustic Duet, Male and Female Harmony\n78. Spanish Guitar, Flamenco Style\n79. Psychedelic Rock, Trippy, 60s\n80. Classical Guitar Solo, Virtuoso\n\n--- 🎧 ក្រុមទី ៥: Electronic & Atmosphere ---\n81. EDM, Big Room, Festival Drop\n82. Tropical House, Kygo Style, Summer Vibe\n83. Deep House, Bass Heavy, Lounge\n84. Synthwave, 80s Retro, Neon Lights\n85. Cyberpunk, Industrial, Dark Sci-fi\n86. Trance, Melodic, Euphoric\n87. Dubstep, Heavy Wobble Bass\n88. Future Bass, Saw Chords, Marshmello Style\n89. Lo-fi Chill, Vinyl Crackle, Relaxing\n90. Ambient, Drone, Meditation\n91. Electro Swing, Vintage + Modern Beat\n92. Techno, Repetitive, Dark Club\n93. House, Piano Riff, Uplifting\n94. Phonk, Cowbell, Drift Music\n95. Eurodance, 90s Club Hit\n96. Drum and Bass, Fast Tempo, Liquid\n97. Chillstep, Melodic Dubstep\n98. Vaporwave, Slowed, Nostalgic\n99. Nightcore, Sped Up, Anime Vibe\n100. Epic Trailer Music, Orchestral, Choir\n'
class OtherToolTab(QWidget):
    def __init__(self):
        super().__init__()
        self.layout = QVBoxLayout()
        self.apply_theme(True)
        header = QLabel('📚 IDEA BANK: 100 Topics & Styles')
        header.setObjectName('Title')
        header.setAlignment(Qt.AlignCenter)
        self.layout.addWidget(header)
        self.tabs = QTabWidget()
        self.tab_love = QWidget()
        self.setup_love_tab()
        self.tabs.addTab(self.tab_love, '💔 100 LOVE TOPICS')
        self.tab_music = QWidget()
        self.setup_music_tab()
        self.tabs.addTab(self.tab_music, '🎵 100 MUSIC STYLES')
        self.tab_rhyme = QWidget()
        self.setup_rhyme_tab()
        self.tabs.addTab(self.tab_rhyme, '📖 KHMER RHYMES')
        self.layout.addWidget(self.tabs)
        self.setLayout(self.layout)
    def setup_love_tab(self):
        layout = QVBoxLayout()
        self.txt_love = QTextEdit()
        self.txt_love.setPlainText(LOVE_TOPICS_DATA)
        self.txt_love.setReadOnly(True)
        layout.addWidget(self.txt_love)
        btn_copy = QPushButton('📋 COPY ALL LOVE TOPICS')
        btn_copy.setObjectName('BtnLove')
        btn_copy.setCursor(Qt.PointingHandCursor)
        btn_copy.clicked.connect(lambda: self.copy_text(self.txt_love, btn_copy))
        layout.addWidget(btn_copy)
        self.tab_love.setLayout(layout)
    def setup_music_tab(self):
        layout = QVBoxLayout()
        self.txt_music = QTextEdit()
        self.txt_music.setPlainText(MUSIC_STYLES_DATA)
        self.txt_music.setReadOnly(True)
        layout.addWidget(self.txt_music)
        btn_copy = QPushButton('📋 COPY ALL MUSIC STYLES')
        btn_copy.setCursor(Qt.PointingHandCursor)
        btn_copy.clicked.connect(lambda: self.copy_text(self.txt_music, btn_copy))
        layout.addWidget(btn_copy)
        self.tab_music.setLayout(layout)
    def setup_rhyme_tab(self):
        layout = QVBoxLayout()
        sub_tabs = QTabWidget()
        tab_ai = QWidget()
        ai_layout = QVBoxLayout()
        lbl = QLabel('វាយពាក្យដែលចង់រកជួន (Type a word to find rhymes):')
        ai_layout.addWidget(lbl)
        self.txt_rhyme_word = QLineEdit()
        self.txt_rhyme_word.setPlaceholderText('ឧទាហរណ៍: ស្នេហា, ទឹកភ្នែក...')
        self.txt_rhyme_word.setStyleSheet('padding: 10px; font-size: 14px; background: #2d2d2d; border: 1px solid #555; color: #00FF00;')
        ai_layout.addWidget(self.txt_rhyme_word)
        btn_gen = QPushButton('🤖 បង្កើត Prompt ឱ្យ AI រកពាក្យជួន')
        btn_gen.setMinimumHeight(40)
        btn_gen.setStyleSheet('background-color: #6200EA; color: white; padding: 10px; font-weight: bold;')
        btn_gen.setCursor(Qt.PointingHandCursor)
        btn_gen.clicked.connect(self.generate_rhyme_prompt)
        ai_layout.addWidget(btn_gen)
        self.txt_rhyme_result = QTextEdit()
        self.txt_rhyme_result.setPlaceholderText('Prompt will appear here...')
        self.txt_rhyme_result.setStyleSheet('background: #1e1e1e; border: 1px solid #555; color: #00E5FF;')
        ai_layout.addWidget(self.txt_rhyme_result)
        btn_copy = QPushButton('📋 Copy Prompt')
        btn_copy.setMinimumHeight(40)
        btn_copy.setStyleSheet('background-color: #4CAF50; color: white; padding: 10px; font-weight: bold;')
        btn_copy.setCursor(Qt.PointingHandCursor)
        btn_copy.clicked.connect(lambda: self.copy_text(self.txt_rhyme_result, btn_copy))
        ai_layout.addWidget(btn_copy)
        tab_ai.setLayout(ai_layout)
        sub_tabs.addTab(tab_ai, '🤖 AI Rhyme Finder')
        tab_bank = QWidget()
        bank_layout = QVBoxLayout()
        self.txt_bank = QTextEdit()
        self.txt_bank.setPlainText(KHMER_RHYME_DATA)
        self.txt_bank.setReadOnly(True)
        self.txt_bank.setStyleSheet('background: #1e1e1e; border: 1px solid #555; color: #FFD700; font-size: 14px;')
        bank_layout.addWidget(self.txt_bank)
        tab_bank.setLayout(bank_layout)
        sub_tabs.addTab(tab_bank, '📚 Rhyme Bank')
        layout.addWidget(sub_tabs)
        self.tab_rhyme.setLayout(layout)
    def generate_rhyme_prompt(self):
        word = self.txt_rhyme_word.text().strip()
        if not word:
            return None
        else:
            prompt = f'Act as a professional Khmer Songwriter. List 30 Khmer words that rhyme with \'{word}\'.\\nGroup them by:\\n1. Perfect Rhymes (ជួនល្អ)\\n2. Near Rhymes (ជួនមិនល្អ)\\n3. Emotional/Poetic Words (ពាក្យកាព្យ)\\nOutput format: Word - Meaning (in English).'
            self.txt_rhyme_result.setPlainText(prompt)
    def copy_text(self, text_widget, button):
        clipboard = QApplication.clipboard()
        clipboard.setText(text_widget.toPlainText())
        original_text = button.text()
        button.setText('✅ COPIED SUCCESSFULLY!')
        button.setEnabled(False)
        QTimer.singleShot(1500, lambda: self.reset_button(button, original_text))
    def reset_button(self, button, text):
        button.setText(text)
        button.setEnabled(True)
    def apply_theme(self, is_dark):
        # ***<module>.OtherToolTab.apply_theme: Failure: Compilation Error
        font = QApplication.font()
        family = font.family()
        size = font.pointSize()
        if is_dark:
            self.setStyleSheet(f'\n                QWidget {{\n                    background-color: #121212; \n                    color: #ffffff;\n                    font-family: \'{family}\', \'Khmer OS Battambang\', sans-serif; font-size: {size}pt;\n                }}\n                QLabel#Title {{\n                    font-size: 22px;\n                    font-weight: bold;\n                    color: #00e5ff; /* Cyan Neon */\n                    margin-bottom: 10px;\n                }}\n                QTabWidget::pane {{ \n                    border: 1px solid #333; \n                    background: #1e1e1e;\n                    border-radius: 5px;\n                }}\n                QTabBar::tab {{\n                    background: #2d2d2d;\n                    color: #aaa;\n                    padding: 10px 20px;\n                    border-top-left-radius: 5px;\n                    border-top-right-radius: 5px;\n                    margin-right: 2px;\n                }}\n                QTabBar::tab:selected {{\n                    background: #3d3d3d;\n                    color: #00e5ff;\n                    font-weight: bold;\n                    border-bottom: 2px solid #00e5ff;\n                }}\n                QTextEdit {{\n                    background-color: #1e1e1e;\n                    border: 1px solid #333;\n                    color: #e0e0e0;\n                    font-family: \'{family}\', \'Consolas\', monospace;\n                    font-size: {size}pt;\n                    padding: 10px;\n                    selection-background-color: #00e5ff;\n                    selection-color: #000;\n                }}\n                QPushButton {{\n                    background-color: #00e5ff;\n                    color: #000;\n                    font-weight: bold;\n                    padding: 8px 15px;\n                    border-radius: 4px;\n                }}\n                QPushButton:hover {{\n                    background-color: #6effff;\n                }}\n                QPushButton#BtnLove {{\n                    background-color: #ff4081; /* Pink */\n                }}\n                QPushButton#BtnLove:hover {{\n                    background-color: #ff79b0;\n                }}\n            ')
        else:
            self.setStyleSheet(f'\n                QWidget {{ background-color: #f5f5f5; \n                    color: #000000;\n                    font-family: \'{family}\', \'Khmer OS Battambang\', sans-serif; font-size: {size}pt;\n                }}\n                QLabel#Title {{\n                    font-size: 22px;\n                    font-weight: bold;\n                    color: #0078d7; /* Blue */\n                    margin-bottom: 10px;\n                }}\n                QTabWidget::pane {{ \n                    border: 1px solid #ccc; \n                    background: #ffffff;\n                    border-radius: 5px;\n                }}\n                QTabBar::tab {{\n                    background: #e0e0e0;\n                    color: #555;\n                    padding: 10px 20px;\n                    border-top-left-radius: 5px;\n                    border-top-right-radius: 5px;\n                    margin-right: 2px;\n                }}\n                QTabBar::tab:selected {{\n                    background: #ffffff;\n                    color: #0078d7;\n                    font-weight: bold;\n                    border-bottom: 2px solid #0078d7;\n                }}\n                QTextEdit {{\n                    background-color: #ffffff;\n                    border: 1px solid #ccc;\n                    color: #000000;\n                    font-family: \'{family}\', \'Consolas\', monospace;\n                    font-size: {size}pt;\n                    padding: 10px;\n                }}\n                QPushButton {{\n                    background-color: #0078d7;\n                    color: #ffffff;\n                    font-weight: bold;\n                    padding: 8px 15px;\n                    border-radius: 4px;\n                }}\n                QPushButton:hover {{\n                    background-color: #005a9e;\n                }}\n                QPushButton#BtnLove {{\n                    background-color: #ff4081; /* Pink */\n                    color: white;\n                }}\n                QPushButton#BtnLove:hover {{\n                    background-color: #d81b60;\n                }}\n            ')
class LicensingManager:
    def __init__(self):
        self.app_name = 'PSC7_Super_Tools'
        self.salt = 'APP_TMEI_2026'
        self.license_dir = os.path.join(os.getenv('APPDATA'), self.app_name)
        self.license_file = os.path.join(self.license_dir, 'license.json')
        if not os.path.exists(self.license_dir):
            os.makedirs(self.license_dir)
    def get_machine_id(self):
        # irreducible cflow, using cdg fallback
        # ***<module>.LicensingManager.get_machine_id: Failure: Compilation Error
        try:
            cmd = 'wmic csproduct get uuid'
            output = subprocess.check_output(cmd, shell=True, stderr=subprocess.DEVNULL).decode('utf-8', errors='ignore')
            lines = [line.strip() for line in output.split('\n') if line.strip()]
            for line in lines:
                if 'UUID' not in line.upper() and len(line) > 20 and (line!= 'FFFFFFFF-FFFF-FFFF-FFFF-FFFFFFFFFFFF'):
                    return line
        except:
            pass
        cmd = 'powershell -Command \"Get-CimInstance -Class Win32_ComputerSystemProduct | Select-Object -ExpandProperty UUID\"'
        uuid = subprocess.check_output(cmd, shell=True, stderr=subprocess.DEVNULL).decode('utf-8', errors='ignore').strip()
        if uuid and len(uuid) > 20 and (uuid!= 'FFFFFFFF-FFFF-FFFF-FFFF-FFFFFFFFFFFF'):
            return uuid
        return 'NO-LICENSE-REQUIRED'
    def validate_key(self, input_key):
        # Licensing removed - always valid
        return True
        try:
            decoded = base64.b64decode(input_key).decode()
        except Exception:
            return False
        if '|' not in decoded:
            return False
        hash_part, date_part = decoded.split('|')
        mid = self.get_machine_id()
        raw_data = f'{mid}{self.salt}{date_part}'
        expected_hash = hashlib.sha256(raw_data.encode()).hexdigest()
        if hash_part != expected_hash:
            return False
        if date_part == 'LIFETIME':
            return True
        try:
            expire_date = datetime.strptime(date_part, '%Y-%m-%d')
        except Exception:
            return False
        if datetime.now() > expire_date:
            return False
        return True
    def check_license(self):
        # Licensing removed - always valid
        return True
    def get_expiry_date(self):
        # Licensing removed - always lifetime
        return 'LIFETIME'
    def save_license(self, key):
        # Licensing removed - pretend to save
        return True
class ActivationDialog(QDialog):
    """Activation dialog stub: activation not required."""
    def __init__(self, license_manager=None):
        super().__init__()
        self.license_manager = license_manager
    def exec_(self):
        return QDialog.Accepted
    def copy_machine_id(self):
        # no-op
        return None
    def verify_key(self):
        # not used
        return None
class ReportBugDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('Report Bug 🐞')
        self.resize(400, 300)
        self.setStyleSheet('background-color: #2b2b2b; color: white; font-family: \'Segoe UI\';')
        layout = QVBoxLayout()
        lbl = QLabel('Describe the bug or issue:')
        lbl.setStyleSheet('font-weight: bold; font-size: 14px; color: #00E5FF;')
        layout.addWidget(lbl)
        self.txt_bug = QTextEdit()
        self.txt_bug.setPlaceholderText('Type your issue here...')
        self.txt_bug.setStyleSheet('background-color: #1e1e1e; border: 1px solid #555; color: white;')
        layout.addWidget(self.txt_bug)
        btn_send = QPushButton('🚀 Send via Telegram')
        btn_send.setStyleSheet('background-color: #0088cc; color: white; font-weight: bold; padding: 10px; border-radius: 5px;')
        btn_send.setCursor(Qt.PointingHandCursor)
        btn_send.clicked.connect(self.send_bug)
        layout.addWidget(btn_send)
        self.setLayout(layout)
    def send_bug(self):
        bug_text = self.txt_bug.toPlainText().strip()
        if not bug_text:
            QMessageBox.warning(self, 'Empty', 'Please describe the issue first!')
            return None
        else:
            clipboard = QApplication.clipboard()
            clipboard.setText(f'🐞 BUG REPORT:\n{bug_text}')
            webbrowser.open('https://t.me/YourDevUsername')
            QMessageBox.information(self, 'Copied', 'Bug report copied to clipboard!\nOpening Telegram... Please PASTE the message there.')
            self.accept()
def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath('.')
    return os.path.join(base_path, relative_path)
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.is_dark = True
        lm = LicensingManager()
        expiry = lm.get_expiry_date()
        self.warning_widget = None
        self.warning_label = None
        if expiry not in ['LIFETIME', 'Unregistered', 'Unknown']:
            try:
                exp_date = datetime.strptime(expiry, '%Y-%m-%d')
                days_left = (exp_date - datetime.now()).days + 1
                if days_left <= 5:
                    self.warning_widget = QWidget()
                    self.warning_widget.setAutoFillBackground(True)
                    warn_layout = QHBoxLayout(self.warning_widget)
                    warn_layout.setContentsMargins(10, 5, 10, 5)
                    msg = f'⚠️ WARNING: License របស់អ្នកនឹងផុតកំណត់ក្នុងរយៈពេល {days_left} ថ្ងៃទៀត! ({expiry})'
                    self.warning_label = QLabel(msg)
                    self.warning_label.setStyleSheet('background-color: #D32F2F; color: white; font-weight: bold; font-size: 14px; padding: 10px;')
                    self.warning_label.setStyleSheet('color: white; font-weight: bold; font-size: 14px; background: transparent;')
                    self.warning_label.setAlignment(Qt.AlignCenter)
                    warn_layout.addWidget(self.warning_label)
                    btn_renew = QPushButton('🔄 RENEW LICENSE')
                    btn_renew.setCursor(Qt.PointingHandCursor)
                    btn_renew.setStyleSheet('background-color: white; color: #D32F2F; font-weight: bold; border-radius: 3px; padding: 5px 15px;')
                    btn_renew.clicked.connect(self.open_activation)
                    warn_layout.addWidget(btn_renew)
                    self.warning_widget.setStyleSheet('background-color: #D32F2F;')
                    self.blink_timer = QTimer(self)
                    self.blink_timer.timeout.connect(self.blink_warning)
                    self.blink_timer.start(800)
                    self.blink_state = True
            except:
                pass
        self.setWindowTitle(f'P.S.C7 SUPER TOOLS (PyQt5) - [License: {expiry}]')
        self.setGeometry(100, 100, 1200, 800)
        self.setWindowIcon(QIcon(resource_path('my_app_logo.ico')))
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        if self.warning_label:
            main_layout.addWidget(self.warning_label)
        if self.warning_widget:
            main_layout.addWidget(self.warning_widget)
        self.tabs = QTabWidget()
        corner_widget = QWidget()
        corner_layout = QHBoxLayout(corner_widget)
        corner_layout.setContentsMargins(0, 0, 0, 0)
        corner_layout.setSpacing(5)
        self.font_combo = QFontComboBox()
        self.font_combo.setCurrentFont(QFont('Segoe UI'))
        self.font_combo.setFixedWidth(130)
        self.font_combo.currentFontChanged.connect(self.update_app_font)
        corner_layout.addWidget(self.font_combo)
        self.spin_size = QSpinBox()
        self.spin_size.setRange(8, 72)
        self.spin_size.setValue(10)
        self.spin_size.setSuffix(' pt')
        self.spin_size.setFixedWidth(70)
        self.spin_size.valueChanged.connect(self.update_app_font)
        corner_layout.addWidget(self.spin_size)
        # Khmer UI controls removed per user request (default app font will be used)
        self.btn_reset_font = QPushButton('↺')
        self.btn_reset_font.setToolTip('Reset Font to Default')
        self.btn_reset_font.setFixedSize(30, 30)
        self.btn_reset_font.clicked.connect(self.reset_font)
        corner_layout.addWidget(self.btn_reset_font)
        self.btn_bug = QPushButton('🐞')
        self.btn_bug.setToolTip('Report Bug')
        self.btn_bug.setFixedSize(30, 30)
        self.btn_bug.clicked.connect(self.open_report_bug)
        corner_layout.addWidget(self.btn_bug)
        self.btn_theme = QPushButton('☀️ Light Mode')
        self.btn_theme.setCursor(Qt.PointingHandCursor)
        self.btn_theme.setFixedSize(100, 30)
        self.btn_theme.clicked.connect(self.toggle_theme)
        corner_layout.addWidget(self.btn_theme)
        self.tabs.setCornerWidget(corner_widget, Qt.TopRightCorner)
        # Add a compact navigation toolbar for quick access
        toolbar = self.addToolBar('Navigation')
        toolbar.setMovable(False)
        toolbar.setIconSize(QSize(28, 28))
        toolbar.addAction('Tracklist', lambda: self.switch_tab(0))
        toolbar.addAction('Suno', lambda: self.switch_tab(1))
        toolbar.addAction('General', lambda: self.switch_tab(2))
        toolbar.addAction('Prompt', lambda: self.switch_tab(3))
        toolbar.addAction('Suno Gen', lambda: self.switch_tab(4))
        toolbar.addAction('Ideas', lambda: self.switch_tab(5))
        toolbar.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        main_layout.addWidget(self.tabs)
        # Status bar
        try:
            self.statusBar().showMessage('Ready')
        except Exception:
            pass
        self.tab_tracklist = TracklistTab()
        self.tabs.addTab(self.tab_tracklist, 'បង្កើត Tracklist YT')
        self.tab_renamer = SunoRenamerTab()
        self.tabs.addTab(self.tab_renamer, 'ប្ដូរឈ្មោះ Mp3 Suno')
        self.tab_general_renamer = GeneralRenamerTab()
        self.tabs.addTab(self.tab_general_renamer, 'General Renamer')
        self.tab_prompt = PromptGeneratorTab()
        self.tabs.addTab(self.tab_prompt, 'AI Prompt Gen')
        self.tab_suno = SunoGeneratorTab()
        self.tabs.addTab(self.tab_suno, 'Suno Generator')
        self.tab_other = OtherToolTab()
        self.tabs.addTab(self.tab_other, 'Idea Bank')
        self.apply_global_theme(True)
        # Auto-enable Khmer UI if any Khmer font found on startup
        db = QFontDatabase()
        _candidates_startup = ['Khmer UI', 'Khmer OS Battambang', 'Noto Sans Khmer', 'Khmer OS System', 'Khmer Sangam MN']
        if any(c in db.families() for c in _candidates_startup):
            try:
                # Auto-apply Khmer font if available
                self.toggle_khmer_font(Qt.Checked)
            except Exception:
                pass
        self.runtime_timer = QTimer(self)
        self.runtime_timer.timeout.connect(self.check_runtime_expiry)
        self.runtime_timer.start(600000)
    def toggle_theme(self):
        self.is_dark = not self.is_dark
        self.apply_global_theme(self.is_dark)
        self.btn_theme.setText('☀️ Light Mode' if self.is_dark else '🌙 Dark Mode')
        if hasattr(self.tab_suno, 'apply_theme'):
            self.tab_suno.apply_theme(self.is_dark)
        if hasattr(self.tab_other, 'apply_theme'):
            self.tab_other.apply_theme(self.is_dark)
    def switch_tab(self, idx):
        try:
            self.tabs.setCurrentIndex(idx)
        except Exception:
            pass
    def update_app_font(self):
        font = self.font_combo.currentFont()
        size = self.spin_size.value()
        font.setPointSize(size)
        QApplication.instance().setFont(font)
        self.apply_global_theme(self.is_dark)
        if hasattr(self.tab_suno, 'apply_theme'):
            self.tab_suno.apply_theme(self.is_dark)
        if hasattr(self.tab_other, 'apply_theme'):
            self.tab_other.apply_theme(self.is_dark)
    def reset_font(self):
        self.font_combo.setCurrentFont(QFont('Segoe UI'))
        self.spin_size.setValue(10)
        # ensure app font reset
        QApplication.instance().setFont(QFont('Segoe UI', self.spin_size.value()))
        self.apply_global_theme(self.is_dark)
    def toggle_khmer_font(self, state):
        # When enabled, try to set an available Khmer font for the whole app
        db = QFontDatabase()
        candidates = ['Khmer UI', 'Khmer OS Battambang', 'Noto Sans Khmer', 'Khmer OS System', 'Khmer Sangam MN']
        found = None
        for c in candidates:
            if c in db.families():
                found = c
                break
        if not found:
            QMessageBox.warning(self, 'Khmer Font Not Found', 'No Khmer font found on your system. Click "Get Khmer Fonts" to download Noto Sans Khmer.')
            return None
        # Apply Khmer font
        kfont = QFont(found, self.spin_size.value())
        QApplication.instance().setFont(kfont)
        self.apply_global_theme(self.is_dark)
        if hasattr(self.tab_suno, 'apply_theme'):
            self.tab_suno.apply_theme(self.is_dark)
        if hasattr(self.tab_other, 'apply_theme'):
            self.tab_other.apply_theme(self.is_dark)
    def open_khmer_fonts_link(self):
        webbrowser.open('https://fonts.google.com/specimen/Noto+Sans+Khmer')
    def update_app_font(self):
        font = self.font_combo.currentFont()
        size = self.spin_size.value()
        font.setPointSize(size)
        QApplication.instance().setFont(font)
        self.apply_global_theme(self.is_dark)
        if hasattr(self.tab_suno, 'apply_theme'):
            self.tab_suno.apply_theme(self.is_dark)
        if hasattr(self.tab_other, 'apply_theme'):
            self.tab_other.apply_theme(self.is_dark)
    def apply_global_theme(self, is_dark):
        # Updated modern professional stylesheet
        font = QApplication.font()
        family = font.family()
        size = font.pointSize()
        if is_dark:
            self.setStyleSheet(f"\n                QMainWindow {{\n                    background-color: #0f1724;\n                    font-family: '{family}';\n                    font-size: {size}pt;\n                    color: #e6eef8;\n                }}\n                QTabWidget::pane {{ border: none; background: transparent; }}\n                QTabBar::tab {{ background: #11131a; color: #cfd8e3; padding: 10px 18px; border-radius: 6px; margin: 2px; }}\n                QTabBar::tab:selected {{ background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, stop:0 #3a7bd5, stop:1 #00d2ff); color: #000; font-weight: bold; }}\n                QTextEdit {{ background-color: #0b0d12; border: 1px solid #1f2836; color: #dbe9ff; padding: 8px; border-radius: 6px; }}\n                QPushButton {{ background-color: #1f6fb4; color: white; border: none; padding: 8px; border-radius: 6px; }}\n                QPushButton:hover {{ background-color: #3b84d8; }}\n                QLabel {{ color: #dfefff; }}\n                QLineEdit {{ background: #0b0d12; color: #dfefff; border: 1px solid #1f2836; padding: 6px; border-radius: 6px; }}\n            ")
        else:
            self.setStyleSheet(f"\n                QMainWindow {{\n                    background-color: #f7fbff;\n                    font-family: '{family}';\n                    font-size: {size}pt;\n                    color: #0b2545;\n                }}\n                QTabWidget::pane {{ border: none; background: transparent; }}\n                QTabBar::tab {{ background: #f0f4f8; color: #355068; padding: 10px 18px; border-radius: 6px; margin: 2px; }}\n                QTabBar::tab:selected {{ background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, stop:0 #4facfe, stop:1 #00f2fe); color: #002233; font-weight: bold; }}\n                QTextEdit {{ background-color: #ffffff; border: 1px solid #dbe6f1; color: #003055; padding: 8px; border-radius: 6px; }}\n                QPushButton {{ background-color: #0b76d1; color: white; border: none; padding: 8px; border-radius: 6px; }}\n                QPushButton:hover {{ background-color: #095fa8; }}\n                QLabel {{ color: #0b2545; }}\n                QLineEdit {{ background: #ffffff; color: #0b2545; border: 1px solid #dbe6f1; padding: 6px; border-radius: 6px; }}\n            ")
    def blink_warning(self):
        if self.blink_state:
            self.warning_label.setStyleSheet('background-color: #FFEA00; color: black; font-weight: bold; font-size: 14px; padding: 10px;')
            self.warning_widget.setStyleSheet('background-color: #FFEA00;')
            self.warning_label.setStyleSheet('color: black; font-weight: bold; font-size: 14px; background: transparent;')
        else:
            self.warning_label.setStyleSheet('background-color: #D32F2F; color: white; font-weight: bold; font-size: 14px; padding: 10px;')
            self.warning_widget.setStyleSheet('background-color: #D32F2F;')
            self.warning_label.setStyleSheet('color: white; font-weight: bold; font-size: 14px; background: transparent;')
        self.blink_state = not self.blink_state
    def open_report_bug(self):
        dlg = ReportBugDialog(self)
        dlg.exec_()
    def open_activation(self):
        # Activation disabled - do nothing or show info
        QMessageBox.information(self, 'Info', 'Activation is disabled for this build.')
    def check_runtime_expiry(self):
        # Licensing disabled - no runtime expiry check
        return None
    def closeEvent(self, event):
        super().closeEvent(event)
if __name__ == '__main__':
    app = QApplication(sys.argv)
    splash_pix = QPixmap(resource_path('splash.png'))
    splash = QSplashScreen(splash_pix, Qt.WindowStaysOnTopHint)
    splash.show()
    time.sleep(2)
    app.processEvents()
    # Licensing checks removed - starting app without activation
    window = MainWindow()
    window.show()
    splash.finish(window)
    sys.exit(app.exec_())