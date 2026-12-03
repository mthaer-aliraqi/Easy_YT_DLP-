from pathlib import Path
import sys , os 
from PySide6.QtGui import QAction , QActionGroup
from PySide6.QtCore import QSettings , QProcess, QTimer , Qt
from PySide6.QtWidgets import (
    QWidget , QApplication , QLabel , QVBoxLayout,QHBoxLayout,QMenu,
    QRadioButton , QLineEdit , QFileDialog,QTextEdit,QPushButton,QButtonGroup
    )

class GUI(QWidget):
    def __init__(self):
        super().__init__()

        # languages
        self.settings = QSettings("ydlp_gui","language")

        # get file_script_folder
        self.SCRIPT_FOLDER = Path(__file__).resolve().parent

        self.txt_lang = {
            "en":{
                "label_lang":"language : ",
                "label_alert":"Alert : ",
                "textfiled_alert":"""**DISCLAIMER**

This app is an independent GUI for yt-dlp and is not affiliated with YouTube, yt-dlp, or any platform.

You are solely responsible for how you use this tool and for complying with all applicable laws and platform terms of service.

The developer does not condone or support any unlawful, unethical, or religiously prohibited (haram) use, including copyright infringement or downloading content without permission.

This software is provided "as is," without warranty of any kind.

The developer is not responsible for any damage to software, hardware, or data, nor for any legal consequences arising from your use of this tool.

Use at your own risk. If you do not agree, do not use this software.
""",
                "label_info":"Put Information :",
                "line_link":"Video Link",
                "line_path":"Download Path",
                "btn_filepicker":"choose path",
                "label_term":"Terminal",
                "label_type":"Media Type :",
                "radio_video":"Video",
                "radio_audio":"Audio",
                "label_vquality":"Quality :",
                "label_aquality":"Audio Quality :",
                "btn_quality":" click to select",
                "btn_download":"start download",
                "btn_cancel":"cancel download"
            },
            "ar":{
                "label_lang":"اللغة : ",
                "label_alert":"تنبيه : ",
                "textfiled_alert":"""**إخلاء المسؤولية**

هذا التطبيق واجهة رسومية مستقلة لـ yt-dlp وليس تابعًا لـ YouTube أو yt-dlp أو أي منصة أخرى.

أنت وحدك المسؤول عن كيفية استخدامك لهذه الأداة وعن الالتزام بجميع القوانين المعمول بها وشروط خدمة المنصات.

لا يقر المطور ولا يدعم أي استخدام غير قانوني أو غير أخلاقي أو محرم شرعًا، بما في ذلك انتهاك حقوق النشر أو تنزيل المحتوى دون إذن.

يُقدَّم هذا البرنامج "كما هو" دون أي ضمان من أي نوع.

المطور غير مسؤول عن أي ضرر يلحق بالبرامج أو الأجهزة أو البيانات، ولا عن أي عواقب قانونية تنشأ عن استخدامك لهذه الأداة.

استخدمها على مسؤوليتك الخاصة. إذا كنت لا توافق، فلا تستخدم هذا البرنامج.
""",
                "label_info":"ضع المعلومات :",
                "line_link":"رابط الفيديو",
                "line_path":"مكان التنزيل",
                "btn_filepicker":"اختيار المسار",
                "label_term":"الطرفية",
                "label_type":"نوع الوسائط :",
                "radio_video":"فيديو",
                "radio_audio":"صوت",
                "label_vquality":"الجودة : ",
                "label_aquality":"جودة الصوت : ",
                "btn_quality":"اضغط لتختار",
                "btn_download":"بدء التنزيل",
                "btn_cancel":"الغاء التنزيل"
            }
        }

        # is bash runninig 
        self.is_running = False
        # is cancel button clicked
        self.was_canceled = False

        # video quality values
        self.item_key = ""
        self.item_value = ""

        self.dict_vquality = [
            ("1080p", "1080"),
            ("720p",  "720"),
            ("480p",  "480"),
            ("360p",  "360"),
            ("240p",  "240"),
            ("144p",  "144"),
        ]

        self.dict_aquality = [
            ("245 kbps","245"),
            ("190 kbps","190"),
            ("170 kbps","170"),
            ("130 kbps","130"),
            ("100 kbps","100"),
            ("75 kbps","75"),
            ("55 kbps","55"),
            ("45 kbps","45"),
            ("35 kbps","35"),
            ("30 kbps","30"),
            ("20 kbps","20")
        ]

        # ui and languages
        self.setup_ui()
        self.apply_languages()

        # timer for cancel
        self.kill_timer = QTimer(self)
        self.kill_timer.setSingleShot(True)
        self.kill_timer.setInterval(3000)
        self.kill_timer.timeout.connect(self.force_cancel)

        # shell runner
        self.process = QProcess()
        self.process.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels) 
        
        # connections
        # terminal
        self.process.readyReadStandardOutput.connect(self.on_readyoutput)
        self.process.finished.connect(self.on_fnished)
        self.process.errorOccurred.connect(self.on_error)
        # radio buttons language
        self.radio_en.toggled.connect(self.on_check)
        # self.radio_ar.toggled.connect(self.on_check)
        # file-picker
        self.btn_filepicker.clicked.connect(self.on_filepicker)
        # mdeia type selector
        self.radio_video.toggled.connect(self.on_switch_mediatype)
        self.radio_audio.toggled.connect(self.on_switch_mediatype)
        # action quality list 
        self.groupe_action.triggered.connect(self.on_quality_select)
        # startdownloading
        self.btn_download.clicked.connect(self.on_download_clicked)
        # cancel download
        self.btn_cancel.clicked.connect(self.on_cancel)


    def setup_ui(self):
        # main layout (container)
        self.main_layout = QVBoxLayout()

        # languages
        self.label_lang = QLabel()
        self.radio_ar = QRadioButton("العربية")
        self.radio_en = QRadioButton("english")

        # groupe the radios
        self.groupe_lang = QButtonGroup(self)
        self.groupe_lang.addButton(self.radio_en)
        self.groupe_lang.addButton(self.radio_ar)

        # (ALERT) disclaimer and Privacy and MIT
        self.label_alert = QLabel()
        self.label_alert.setStyleSheet("color : rgb(255, 221, 0)")
        self.textfiled_alert = QTextEdit(readOnly=True)
        self.textfiled_alert.setMaximumHeight(150)

        # info picker
        self.label_info = QLabel()
        self.line_link = QLineEdit()
        self.line_path = QLineEdit()
        self.btn_filepicker = QPushButton()
        self.container_path = QHBoxLayout()
        self.container_path.addWidget(self.line_path)
        self.container_path.addWidget(self.btn_filepicker)

        # media type
        self.label_type = QLabel()
        self.radio_video = QRadioButton()
        self.radio_video.setChecked(True)
        self.radio_audio = QRadioButton()

        # groupe radios
        self.groupe_mediatype = QButtonGroup(self)
        self.groupe_mediatype.addButton(self.radio_video)
        self.groupe_mediatype.addButton(self.radio_audio)

        # select quality with menu
        self.label_quality = QLabel()
        self.menu_quality = QMenu(self)
        self.btn_quality = QPushButton()
        self.btn_quality.setMenu(self.menu_quality)
        self.container_quality = QHBoxLayout()
        self.container_quality.addWidget(self.label_quality,1)
        self.container_quality.addWidget(self.btn_quality,3)

        # groupe actions of quality menu
        self.groupe_action = QActionGroup(self)
        self.groupe_action.setExclusive(True)
        # get items
        for key , value in self.dict_vquality:
            action = QAction(key,self)
            action.setCheckable(True)
            action.setData(value)
            self.groupe_action.addAction(action)
            self.menu_quality.addAction(action)

        # start downloading
        self.btn_download = QPushButton()

        # cancel download 
        self.btn_cancel = QPushButton()
        self.btn_cancel.setHidden(True)

        # terminal
        self.label_term = QLabel()
        self.text_term = QTextEdit(readOnly=True)
        self.text_term.setStyleSheet("color : rgb(0, 255, 21)")
        self.text_term.setMaximumHeight(120)
        self.text_term.setPlainText("~ >")

        # add Widgets
        self.main_layout.addWidget(self.label_lang)
        self.main_layout.addWidget(self.radio_ar)
        self.main_layout.addWidget(self.radio_en)
        self.main_layout.addWidget(self.label_alert)
        self.main_layout.addWidget(self.textfiled_alert)
        self.main_layout.addWidget(self.label_info)
        self.main_layout.addWidget(self.line_link)
        # add layout
        self.main_layout.addLayout(self.container_path)
        # add label (widget) media - type
        self.main_layout.addWidget(self.label_type)
        self.main_layout.addWidget(self.radio_video)
        self.main_layout.addWidget(self.radio_audio)
        # add layout
        self.main_layout.addLayout(self.container_quality)
        # add fixed space
        self.main_layout.addSpacing(10)
        # add widget download btn
        self.main_layout.addWidget(self.btn_download)
        self.main_layout.addWidget(self.btn_cancel)
        # add terminal
        self.main_layout.addWidget(self.label_term)
        self.main_layout.addWidget(self.text_term)
        # add to screen
        self.setLayout(self.main_layout)



    def apply_languages(self):
        lang:str = str(self.settings.value("lang","en",type = str))
        if ( lang == "en" ):
            self.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
            self.radio_en.setChecked(True)
        else:
            self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
            self.radio_ar.setChecked(True)

        txt = self.txt_lang.get(lang,self.txt_lang["en"])

        self.label_lang.setText(txt["label_lang"])
        self.label_alert.setText(txt["label_alert"])
        self.textfiled_alert.setPlainText(txt["textfiled_alert"])
        self.label_info.setText(txt["label_info"])
        self.line_link.setPlaceholderText(txt["line_link"])
        self.line_path.setPlaceholderText(txt["line_path"])
        self.btn_filepicker.setText(txt["btn_filepicker"])
        self.label_type.setText(txt["label_type"])
        self.radio_video.setText(txt["radio_video"])
        self.radio_audio.setText(txt["radio_audio"])

        if (self.radio_video.isChecked()):
            self.label_quality.setText(txt["label_vquality"])
        elif (self.radio_audio.isChecked()):
            self.label_quality.setText(txt["label_aquality"])

        self.btn_quality.setText(txt["btn_quality"])
        self.btn_download.setText(txt["btn_download"])
        self.btn_cancel.setText(txt["btn_cancel"])
        self.label_term.setText(txt["label_term"])


    # those functions for Qprocess to run bash commands
    def on_readyoutput(self):
        rawdata = bytes(self.process.readAllStandardOutput().data())
        text = rawdata.decode("utf-8",errors="replace")
        self.text_term.insertPlainText(text)
        self.text_term.ensureCursorVisible()


    def on_fnished(self,exit_code,exit_state):

        self.kill_timer.stop()
        self.is_running = False
        self.btn_cancel.setHidden(True)

        if self.was_canceled:
            result = "Cancelled"
        else:
            result = "Success" if (exit_code == 0) else "Failed !"

        self.text_term.append(f"--- Done (Code : {exit_code}) ---\nResult : {result}")


    def on_error(self,err_msg):
        self.kill_timer.stop()
        self.is_running = False
        self.btn_cancel.setHidden(True)

        if self.was_canceled:
            return

        self.text_term.append(f"{err_msg}\n--- Done (Code : ? ) ---\nResult : Failed !")

    # etc...
    def on_check(self):
        newlang:str = "en" if (self.radio_en.isChecked()) else "ar"
        self.settings.setValue("lang",newlang)
        
        self.apply_languages()


    def on_filepicker(self):
        file_path:str = QFileDialog.getExistingDirectory(
            self,
            "Select Folder",
            str(Path.home()),
            QFileDialog.Option.ShowDirsOnly
            )
        # when canceled
        if (not file_path):
            return
        # adds / at end if not exist
        self.line_path.setText(os.path.join(file_path,""))


    def on_switch_mediatype(self):
        if (self.radio_video.isChecked()):
            self.set_quality_option(self.dict_vquality)
        else:
            self.set_quality_option(self.dict_aquality)

    
    def on_quality_select(self,action):
        # get selected quality
        self.item_key:str = action.text()
        self.item_value:str =  action.data()
        self.btn_quality.setText(self.item_key)


    def on_download_clicked(self):
        if self.is_running:
            return

        url:str = self.line_link.text().strip()
        output_path:str = self.line_path.text().strip()
        media_type:str = "1" if (self.radio_video.isChecked()) else "2" # video = 1 , audio = 2
        quality:str = self.item_value
        script_path:str = str(Path(self.SCRIPT_FOLDER / "scripts" / "runner.sh"))

        if not url:
            self.text_term.append("Error : link field is empty !")
            return
        
        if not quality:
            self.text_term.append("Error : quality not selected !")
            return

        self.text_term.setPlainText("~ >")
        self.is_running = True
        self.was_canceled = False
        self.btn_cancel.setHidden(False)
        
        self.process.start("bash",[script_path,url,output_path,media_type,quality])


    # clear list and recreate menu
    def set_quality_option(self , quality_list):
        # clear list
        for action in self.groupe_action.actions():
            self.groupe_action.removeAction(action)
            self.menu_quality.removeAction(action)
            # clean ram safely
            action.deleteLater()

        # reset variables
        self.item_key= ""
        self.item_value = ""
        btn_text = "choose quality" if (str(self.settings.value("lang","en",type = str)) == "en") else "اختر الجودة"
        self.btn_quality.setText(btn_text)
        # add items depend on type
        for key , value in quality_list:
            action = QAction(key,self)
            action.setCheckable(True)
            action.setData(value)
            self.groupe_action.addAction(action)
            self.menu_quality.addAction(action)


    def on_cancel(self):
        # to make sure it is the same process not new one
        if self.process.state() == QProcess.ProcessState.NotRunning:
            return

        self.was_canceled = True
        self.text_term.append("Cancelling download...")
        # softly cancel 
        self.process.terminate()
        # force close by start timer 
        self.kill_timer.start()


    def force_cancel(self):
        # this will work properly
        if self.process.state() == QProcess.ProcessState.NotRunning:
            return

        # this can kill new download
        # if not self.is_running:
        #     return
        self.text_term.append("Process did not stop, forcing kill...")
        self.process.kill()
        





if __name__=="__main__":
    app = QApplication(sys.argv)
    window = GUI()
    window.setWindowTitle("Youtube Downloader Python")
    window.resize(600,420)
    window.show()
    sys.exit(app.exec())
