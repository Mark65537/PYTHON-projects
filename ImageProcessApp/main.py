import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
from PIL import Image, ImageTk
import cv2
import numpy as np


class ImageApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Image Processing App")
        self.root.geometry("1000x700")

        self.original_image = None
        self.current_image = None

        self.create_ui()

    def create_ui(self):
        top_frame = tk.Frame(self.root)
        top_frame.pack(pady=10)

        tk.Button(
            top_frame,
            text="Загрузить изображение",
            command=self.load_image
        ).grid(row=0, column=0, padx=5)

        tk.Button(
            top_frame,
            text="Снимок с камеры",
            command=self.capture_from_camera
        ).grid(row=0, column=1, padx=5)

        tk.Button(
            top_frame,
            text="Негатив",
            command=self.make_negative
        ).grid(row=0, column=2, padx=5)

        tk.Button(
            top_frame,
            text="Понизить яркость",
            command=self.decrease_brightness
        ).grid(row=0, column=3, padx=5)

        tk.Button(
            top_frame,
            text="Нарисовать круг",
            command=self.draw_circle
        ).grid(row=0, column=4, padx=5)

        channel_frame = tk.LabelFrame(self.root, text="Канал")
        channel_frame.pack(pady=10)

        self.channel_var = tk.StringVar(value="R")

        tk.Radiobutton(
            channel_frame,
            text="Красный",
            variable=self.channel_var,
            value="R"
        ).pack(side=tk.LEFT)

        tk.Radiobutton(
            channel_frame,
            text="Зелёный",
            variable=self.channel_var,
            value="G"
        ).pack(side=tk.LEFT)

        tk.Radiobutton(
            channel_frame,
            text="Синий",
            variable=self.channel_var,
            value="B"
        ).pack(side=tk.LEFT)

        tk.Button(
            channel_frame,
            text="Показать канал",
            command=self.show_channel
        ).pack(side=tk.LEFT, padx=10)

        self.image_label = tk.Label(self.root)
        self.image_label.pack(expand=True)

    def load_image(self):
        file_path = filedialog.askopenfilename(
            filetypes=[
                ("Images", "*.png *.jpg *.jpeg")
            ]
        )

        if not file_path:
            return

        try:
            image = cv2.imread(file_path)

            if image is None:
                raise Exception("Файл не является изображением")

            self.original_image = image.copy()
            self.current_image = image
            self.display_image(image)

        except Exception as ex:
            messagebox.showerror(
                "Ошибка",
                str(ex)
            )

    def capture_from_camera(self):
        cap = cv2.VideoCapture(0)

        if not cap.isOpened():
            messagebox.showerror(
                "Ошибка",
                "Не удалось открыть веб-камеру"
            )
            return

        ret, frame = cap.read()
        cap.release()

        if not ret:
            messagebox.showerror(
                "Ошибка",
                "Не удалось получить кадр"
            )
            return

        self.original_image = frame.copy()
        self.current_image = frame
        self.display_image(frame)

    def display_image(self, image):
        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

        h, w = rgb.shape[:2]

        max_size = 700

        scale = min(max_size / w, max_size / h, 1)

        new_w = int(w * scale)
        new_h = int(h * scale)

        rgb = cv2.resize(rgb, (new_w, new_h))

        pil_image = Image.fromarray(rgb)

        photo = ImageTk.PhotoImage(pil_image)

        self.image_label.configure(image=photo)
        self.image_label.image = photo

    def show_channel(self):
        if self.current_image is None:
            return

        img = self.current_image.copy()

        channel = self.channel_var.get()

        if channel == "R":
            img[:, :, 0] = 0
            img[:, :, 1] = 0

        elif channel == "G":
            img[:, :, 0] = 0
            img[:, :, 2] = 0

        elif channel == "B":
            img[:, :, 1] = 0
            img[:, :, 2] = 0

        self.display_image(img)

    def make_negative(self):
        if self.current_image is None:
            return

        self.current_image = 255 - self.current_image

        self.display_image(self.current_image)

    def decrease_brightness(self):
        if self.current_image is None:
            return

        value = simpledialog.askinteger(
            "Яркость",
            "Введите значение уменьшения яркости:"
        )

        if value is None:
            return

        img = self.current_image.astype(np.int16)

        img -= value

        img = np.clip(img, 0, 255)

        self.current_image = img.astype(np.uint8)

        self.display_image(self.current_image)

    def draw_circle(self):
        if self.current_image is None:
            return

        params = simpledialog.askstring(
            "Круг",
            "Введите X Y Радиус через пробел\nНапример: 100 150 50"
        )

        if not params:
            return

        try:
            x, y, radius = map(int, params.split())

            img = self.current_image.copy()

            cv2.circle(
                img,
                (x, y),
                radius,
                (0, 0, 255),
                cv2.FILLED
            )

            self.current_image = img
            self.display_image(img)

        except ValueError:
            messagebox.showerror(
                "Ошибка",
                "Введите три целых числа через пробел"
            )


if __name__ == "__main__":
    root = tk.Tk()
    app = ImageApp(root)
    root.mainloop()