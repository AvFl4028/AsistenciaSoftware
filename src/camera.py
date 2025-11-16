import flet as ft
import base64
import threading
import time
import cv2
import excel as excel

from cameraControl import CameraControl

class Camera:
    def __init__(self, page: ft.Page):
        self.page: ft.Page = page
        self.path: str = ""
        # self.page.title = "Vista de Cámara"

        self.camera = CameraControl()
        self.running = False
        self.image_view = None
        self.warning = False;

    def start(self, file_path: str):
        self.path = file_path

        if self.path != "":
            if self.warning:
                self.page.remove(self.page.controls[-1])
                self.warning = False
            # self.page.add(ft.Text(f"Archivo de Excel seleccionado: {self.path}"))
            self.page.update()

        if self.path == "" and not self.warning:
            self.page.add(ft.Text("❌ No se ha seleccionado ningún archivo de Excel."))
            self.warning = True
            return
        if self.path == "" and self.warning:
            return

        self.camera.excel = excel.ExcelEditor(self.path)
        try:
            self.camera.open_camera()
        except Exception as e:
            self.page.add(ft.Text(f"❌ Error al abrir cámara: {e}"))
            return

        self.image_view = ft.Image(width=480, height=360, fit=ft.ImageFit.CONTAIN)
        # self.page.add(self.image_view)

        self.running = True

        # Lanzar hilo de actualización
        t = threading.Thread(target=self.update_camera, daemon=True)
        t.start()

        self.page.window_prevent_close = True
        self.page.on_window_event = lambda e: on_close(e) if e.data == "close" else None

    def update_camera(self):
        while self.running:
            frame = self.camera.get_frame()
            if frame is None:
                continue
            # Convertir el frame a base64
            _, buffer = cv2.imencode(".jpg", frame)
            img_base64 = base64.b64encode(buffer).decode("utf-8")
            self.image_view.src_base64 = img_base64
            try:
                self.image_view.update()
            except:
                break
            time.sleep(0.03)  # ~30 FPS

    # Cerrar cámara cuando se cierre la ventana
    def on_close(self, e):
        self.running = False
        self.camera.close_camera()
        self.page.window.close()

    def close(self):
        self.camera.close_camera()
        self.running = False
