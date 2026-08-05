import sys
import cv2
import numpy as np
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QPushButton, 
                             QVBoxLayout, QHBoxLayout, QLabel, QFileDialog, 
                             QInputDialog, QMessageBox, QRadioButton, QButtonGroup, QSizePolicy)
from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtCore import Qt

class VisionTools(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Обработка изображений")
        self.setGeometry(100, 100, 900, 600)
        
        # Переменные для хранения изображений
        self.original_image = None  # Исходное CV2 (BGR) изображение
        self.processed_image = None # Измененное CV2 (BGR) изображение
        
        self.initUI()
        
    def initUI(self):
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        
        # Главные контейнеры
        main_layout = QHBoxLayout(main_widget)
        left_panel = QVBoxLayout()
        right_panel = QVBoxLayout()
        
        main_layout.addLayout(left_panel, 1)
        main_layout.addLayout(right_panel, 3)
        
        # --- ЛЕВАЯ ПАНЕЛЬ (Управление) ---
        # 1. Загрузка
        left_panel.addWidget(QLabel("<b>Загрузка изображения:</b>"))
        self.btn_load = QPushButton("Открыть файл (PNG/JPG)")
        self.btn_load.clicked.connect(self.load_image)
        left_panel.addWidget(self.btn_load)
        
        self.btn_cam = QPushButton("Снимок с веб-камеры")
        self.btn_cam.clicked.connect(self.capture_camera)
        left_panel.addWidget(self.btn_cam)
        
        left_panel.addSpacing(20)
        
        # 2. Базовый функционал: Цветовые каналы
        left_panel.addWidget(QLabel("<b>Цветовые каналы (RGB):</b>"))
        self.channel_group = QButtonGroup(self)
        self.radio_normal = QRadioButton("Оригинал (Все каналы)")
        self.radio_r = QRadioButton("Красный (R) канал")
        self.radio_g = QRadioButton("Зеленый (G) канал")
        self.radio_b = QRadioButton("Синий (B) канал")
        
        self.radio_normal.setChecked(True)
        
        self.channel_group.addButton(self.radio_normal, 0)
        self.channel_group.addButton(self.radio_r, 1)
        self.channel_group.addButton(self.radio_g, 2)
        self.channel_group.addButton(self.radio_b, 3)
        
        self.channel_group.buttonClicked.connect(self.apply_channel_filter)
        
        left_panel.addWidget(self.radio_normal)
        left_panel.addWidget(self.radio_r)
        left_panel.addWidget(self.radio_g)
        left_panel.addWidget(self.radio_b)
        
        left_panel.addSpacing(20)
        
        # 3. Дополнительные функции
        left_panel.addWidget(QLabel("<b>Дополнительные функции:</b>"))
        
        self.btn_negative = QPushButton("3. Показать негатив")
        self.btn_negative.clicked.connect(self.make_negative)
        left_panel.addWidget(self.btn_negative)
        
        self.btn_rotate = QPushButton("12. Повернуть угол")
        self.btn_rotate.clicked.connect(self.rotate_image)
        left_panel.addWidget(self.btn_rotate)
        
        self.btn_circle = QPushButton("13. Нарисовать круг")
        self.btn_circle.clicked.connect(self.draw_circle)
        left_panel.addWidget(self.btn_circle)
        
        left_panel.addStretch()
        
        # --- ПРАВАЯ ПАНЕЛЬ (Вывод) ---
        self.image_label = QLabel("Изображение не загружено")
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setStyleSheet("border: 1px solid gray; background-color: #f0f0f0;")

        self.image_label.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)
        right_panel.addWidget(self.image_label)

    # --- ЛОГИКА ПРИЛОЖЕНИЯ ---
    
    def display_image(self, img):
        """Конвертирует OpenCV (BGR) в QPixmap и выводит на экран"""
        if img is None:
            return
        
        try:
            h, w, ch = img.shape
            h, w, ch = int(h), int(w), int(ch)
            bytes_per_line = int(ch * w)
            
            rgb_image = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            
            q_img = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format_RGB888)
            pixmap = QPixmap.fromImage(q_img)
            
            # Маштабирование
            max_w = max(100, self.centralWidget().width() - 250)
            max_h = max(100, self.centralWidget().height() - 40)
            
            scaled_pixmap = pixmap.scaled(
                max_w, max_h, 
                Qt.KeepAspectRatio, 
                Qt.SmoothTransformation
            )
            self.image_label.setPixmap(scaled_pixmap)
            
        except Exception as e:
            print(f"Ошибка отображения: {str(e)}")
            
    def load_image(self):
        """Загрузка изображения с диска с проверкой на корректность пути"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Открыть изображение", "", "Изображения (*.png *.jpg *.jpeg)"
        )
        if file_path:
            try:
                # В OpenCV на Windows/Linux могут быть проблемы с кириллицей в путях.
                # Этот способ (через np.fromfile) гарантирует чтение файла даже с русскими буквами в пути:
                img_array = np.fromfile(file_path, np.uint8)
                self.original_image = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
                
                if self.original_image is None:
                    raise ValueError("Файл поврежден или имеет не поддерживаемый OpenCV формат.")
                
                self.processed_image = self.original_image.copy()
                self.radio_normal.setChecked(True)
                self.display_image(self.processed_image)
                
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить изображение: {str(e)}")

    def capture_camera(self):
        """Захват кадра с веб-камеры"""
        cap = cv2.VideoCapture(0) # 0 - дефолтная камера
        if not cap.isOpened():
            QMessageBox.critical(
                self, "Ошибка камеры", 
                "Не удалось подключиться к веб-камере.\n\n"
                "Возможные решения:\n"
                "1. Проверьте физическое подключение камеры.\n"
                "2. Убедитесь, что камера не используется другим приложением (Zoom, Skype).\n"
                "3. В настройках конфиденциальности ОС разрешите доступ к камере для Python."
            )
            return
        
        ret, frame = cap.read()
        cap.release()
        
        if ret:
            self.original_image = frame
            self.processed_image = self.original_image.copy()
            self.radio_normal.setChecked(True)
            self.display_image(self.processed_image)
        else:
            QMessageBox.warning(self, "Ошибка", "Не удалось сделать снимок с камеры.")

    def apply_channel_filter(self):
        """Отображение выбранного цветового канала (R, G или B)"""
        if self.original_image is None:
            return
        
        button_id = self.channel_group.checkedId()
        b, g, r = cv2.split(self.original_image)
        zeros = np.zeros_like(b)
        
        if button_id == 0:   # Оригинал
            self.processed_image = self.original_image.copy()
        elif button_id == 1: # Red (Оставляем только красный, остальные зануляем)
            self.processed_image = cv2.merge([zeros, zeros, r])
        elif button_id == 2: # Green
            self.processed_image = cv2.merge([zeros, g, zeros])
        elif button_id == 3: # Blue
            self.processed_image = cv2.merge([b, zeros, zeros])
            
        self.display_image(self.processed_image)

    # --- МЕТОДЫ ---

    def make_negative(self):
        """Инверсия цветов (негатив)"""
        if self.original_image is None:
            QMessageBox.warning(self, "Внимание", "Сначала загрузите изображение!")
            return
        # Операция НЕ для каждого пикселя
        self.processed_image = cv2.bitwise_not(self.processed_image)
        self.display_image(self.processed_image)

    def rotate_image(self):
        """Вращение изображения на угол, заданный пользователем"""
        if self.original_image is None:
            QMessageBox.warning(self, "Внимание", "Сначала загрузите изображение!")
            return
        
        angle, ok = QInputDialog.getDouble(self, "Вращение", "Введите угол поворота (в градусах):", 0.0, -360.0, 360.0, 1)
        if ok:
            (h, w) = self.processed_image.shape[:2]
            center = (w // 2, h // 2)
            
            # Получаем матрицу аффинного преобразования для поворота
            matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
            self.processed_image = cv2.warpAffine(self.processed_image, matrix, (w, h))
            self.display_image(self.processed_image)

    def draw_circle(self):
        """Рисование красного круга по координатам пользователя"""
        if self.original_image is None:
            QMessageBox.warning(self, "Внимание", "Сначала загрузите изображение!")
            return
            
        # Запрашиваем параметры круга у пользователя через диалоговые окна
        x, ok1 = QInputDialog.getInt(self, "Координаты", "Введите X центра круга:", 50, 0, 5000)
        y, ok2 = QInputDialog.getInt(self, "Координаты", "Введите Y центра круга:", 50, 0, 5000)
        radius, ok3 = QInputDialog.getInt(self, "Размер", "Введите радиус круга:", 30, 1, 2000)
        
        if ok1 and ok2 and ok3:
            # Цвет в OpenCV задается как BGR -> Красный это (0, 0, 255). Толщина линии = 3.
            cv2.circle(self.processed_image, (x, y), radius, (0, 0, 255), 3)
            self.display_image(self.processed_image)

    def resizeEvent(self, event):
        # Перерисовываем картинку при изменении размеров окна приложения, чтобы сохранить адаптивность
        if self.processed_image is not None:
            self.display_image(self.processed_image)
        super().resizeEvent(event)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = VisionTools()
    window.show()
    sys.exit(app.exec_())